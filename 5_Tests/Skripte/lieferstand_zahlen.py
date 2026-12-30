"""Laeuft mit: python3 (System, pcbnew, numpy).  python3 lieferstand_zahlen.py [repo]
Rechnet Zahlen aus README und Doku mit eigenem Knotensolver nach (Netze aus der Platine, Kontakttabelle aus dem Nidec-Datenblatt S. 452: Hebel links 2-3/5-6, rechts 2-1/5-4)."""
import sys,re,math,os,pcbnew as p,numpy as np
R=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); nf=0
def ck(ok,t,x=''): global nf; nf+=not ok; print(('ok     ' if ok else 'FEHLER ')+t,x,flush=True)
rd=lambda f:open(R+'/'+f,encoding='utf8').read(); z=lambda s:float(s.replace('−','-').replace(',','.').replace('–','-'))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from gemeinsam import KURVE,SCHALT,POTI,PLATINEN,BUCHSE,AUSSEN,platinen
platinen(R+'/2_Quelldateien/Platine')   # prueft, dass die Folienkabel gleiche Netze verbinden
PB={n:p.LoadBoard(R+f'/2_Quelldateien/Platine/{n.lower()}_v23.kicad_pcb') for n in PLATINEN}; F={f.GetReference():f for b in PB.values() for f in b.GetFootprints() if f.GetReference() not in ('J1','J2')}; mm=p.ToMM
N=lambda r,k:[q for q in F[r].Pads() if q.GetNumber()==k][0].GetNetname(); pos=lambda r,k:(lambda v:(mm(v.x),mm(v.y)))([q for q in F[r].Pads() if q.GetNumber()==k][0].GetPosition())
val=lambda s:float(re.sub('[kR]','.',s).rstrip('.'))*(1e3 if 'k' in s else 1)
RES={r:val(f.GetValue()) for r,f in F.items() if re.fullmatch(r'R\d+',r)}
def kontakt(sw,richtung):   # richtung: Hebel zeigt nach (dx,dy); geschlossen ist der Kontakt auf der Gegenseite
    o=[]
    for m,e in (('2',('1','3')),('5',('4','6'))): c=pos(sw,m); k=max(e,key=lambda q:-(pos(sw,q)[0]-c[0])*richtung[0]-(pos(sw,q)[1]-c[1])*richtung[1]); o.append((N(sw,m),N(sw,k)))
    return o
OBEN,UNTEN,LINKS,RECHTS=(0,-1),(0,1),(-1,0),(1,0)
KU=KURVE[.15]
def netz(inp,co,send,out,fine,rest=POTI['rest'],res=None):
    r={**RES,**(res or {})}; o=[(N(k,'1'),N(k,'2'),1/v) for k,v in r.items()]; t=np.interp(fine,*zip(*KU))/100
    o+=[(N('RV1','1'),N('RV1','2'),1/max(rest,POTI['wert']*t)),(N('RV1','2'),N('RV1','3'),1/max(.01,POTI['wert']*(1-t)))]
    for s,d in (('SW5',inp),('SW4',co),('SW3',send),('SW1',out)): o+=[(a,c,50.) for a,c in kontakt(s,d)]
    return o
C={c:(N(c,'1'),N(c,'2'),22e-6) for c in ('C2','C3','C4','C5')}
def loes(L,src,f):
    L=list(L)+([(a,c,1/(1.2+1/(2j*math.pi*f*v))) for a,c,v in C.values()]+[(N('C1','1'),N('C1','2'),2j*math.pi*f*1e-8)] if f else [])
    K=sorted({n for a,c,_ in L for n in (a,c)}|{n for s in src for n in s[:2]}); K.remove('GND'); ix={n:i for i,n in enumerate(K)}; Y=np.eye(len(K),dtype=complex)*1e-12; I=np.zeros(len(K),complex)
    def st(a,c,y):
        for u,w in ((a,c),(c,a)):
            if u!='GND':
                Y[ix[u],ix[u]]+=y
                if w!='GND': Y[ix[u],ix[w]]-=y
    for a,c,y in L:
        if a!=c: st(a,c,y)
    for a,c,v,r in src:
        st(a,c,1/r)
        if a!='GND': I[ix[a]]+=v/r
        if c!='GND': I[ix[c]]-=v/r
    V=np.linalg.solve(Y,I); return lambda n:0 if n=='GND' else V[ix[n]]
J={n:x for n,(x,_) in BUCHSE.items()}; jn=lambda j,k:N(J[j],k); last=lambda j,r:[(jn(j,'2'),jn(j,'1'),2/r),(jn(j,'3'),jn(j,'1'),2/r)]; q=lambda j,v,r=150:[(jn(j,'2'),jn(j,'1'),v/2,r/2),(jn(j,'3'),jn(j,'1'),-v/2,r/2)]
db=lambda x:20*math.log10(max(abs(x),1e-12))
def ret(co,x,zl=3000,rs=150,send=OBEN,res=None): V=loes(netz(OBEN,co,send,RECHTS,x,res=res)+last('OUTPUT',zl)+last('SEND',3000),q('RETURN',1,rs)+q('INPUT',0),1000); return db(V(jn('OUTPUT','2'))-V(jn('OUTPUT','3')))
def dry(inp,send=OBEN,rs=150,zl=3000,zs=3000): V=loes(netz(inp,OBEN,send,LINKS,100)+last('OUTPUT',zl)+last('SEND',zs),q('INPUT',1,rs)+q('RETURN',0),1000); return db(V(jn('OUTPUT','2'))-V(jn('OUTPUT','3')))
def ohm(L,a,c): V=loes(L,[(a,c,1.,1.)],0); d=(V(a)-V(c)).real; return d/(1-d)
def lastR(co,x,res=None): V=loes(netz(OBEN,co,OBEN,RECHTS,x,rest=.01,res=res)+last('OUTPUT',3000)+last('SEND',3000),[(jn('RETURN','2'),jn('RETURN','3'),1.,1.)]+q('INPUT',0),1000); d=abs(V(jn('RETURN','2'))-V(jn('RETURN','3'))); return d/(1-d)
nah=lambda a,c,t,s,e='dB': ck(abs(a-c)<=t,s,f'gerechnet {a:.2f}, Doku {c:g} {e}')
# Multimeter-Tabelle der README
rm=rd('README.md')+rd('3_Dokumentation/7_Nachbauen.md'); i2,i1,i3,r2,r3=jn('INPUT','2'),jn('INPUT','1'),jn('INPUT','3'),jn('RETURN','2'),jn('RETURN','3'); w=lambda pat:z(re.search(pat,rm)[1])
for se,sn in ((OBEN,'SEND ON'),(UNTEN,'SEND OFF')):
    for co in (OBEN,UNTEN):
        nah(ohm(netz(OBEN,co,se,LINKS,50),i2,i1)/1e3,w(r'INPUT 0 dB, DRY \| ([\d,]+) kΩ'),.06,f'README INPUT 2-1 DRY, {sn}','kΩ'); nah(ohm(netz(OBEN,co,se,RECHTS,50),i2,i1)/1e3,w(r'INPUT 0 dB, WET \| ([\d,]+) kΩ'),.06,f'README INPUT 2-1 WET, {sn}','kΩ')
        for o in (LINKS,RECHTS): nah(ohm(netz(UNTEN,co,se,o,50),i2,i3)/1e3,w(r'INPUT −34 dB \| ([\d,]+) kΩ'),.06,f'README INPUT 2-3 bei -34 dB, {sn}','kΩ')
for inp in (OBEN,UNTEN):
    for x,pa,t in ((100,r'FINE rechts \| ([\d,]+) kΩ',.06),(0,r'FINE links \| ([\d,]+) kΩ',.06),(50,r'FINE Mitte \| etwa ([\d,]+) kΩ',.3)): nah(ohm(netz(inp,UNTEN,OBEN,RECHTS,x),r2,r3)/1e3,w(pa),t,f'README RETURN 2-3, FINE {x} %','kΩ')
nah(ohm(netz(OBEN,OBEN,OBEN,LINKS,50),jn('RETURN','1'),i1),100,1,'README Pin 1 RETURN gegen INPUT','Ω')
# Pegeltabellen
d2=rd('3_Dokumentation/2_Schaltung.md')+rd('3_Dokumentation/8_Pegel.md')
for co,n in ((OBEN,'0 dB'),(UNTEN,'−20 dB')):
    m=re.search(r'^\| '+n+r' \| (−\d+) dB oder leiser \| (−\d+) dB \| (−\d+) dB \| (−[\d,]+) dB',d2,re.M)
    for x,v in zip((0,25,50,100),m.groups()): nah(ret(co,x),z(v),.75,f'Schaltungsdoku COARSE {n}, FINE {x} %')
    m=re.search(r'^\| COARSE '+n+r' \| '+' \\| '.join([r'(−[\d,]+)']*7)+r' \|',d2,re.M)
    for x,v in zip((0,5,10,25,50,75,100),m.groups()): nah(ret(co,x),z(v),.35,f'Schaltungsdoku Regelweg COARSE {n}, FINE {x} %')
dz=lambda pat,t=None:(lambda m:z(m[1]) if m else ck(False,'Doku-Stelle fehlt: '+pat) or float('nan'))(re.search(pat,t or d2))   # Zahl aus der Doku
nah(ret(OBEN,100,10000),dz(r'Line-Eingang mit 10 kΩ sind es ganz rechts etwa (−[\d,]+) dB'),.15,'Schaltungsdoku Line 10 kΩ, COARSE 0 dB'); nah(ret(UNTEN,100,10000),dz(r'ganz rechts etwa −[\d,]+ dB und (−[\d,]+) dB'),.5,'Schaltungsdoku Line 10 kΩ, COARSE -20 dB')
nah(dry(OBEN),-1.1,.06,'DRY, SEND ON'); nah(dry(UNTEN),dz(r'INPUT: 0 dB oder (−\d+) dB'),.5,'DRY -34 dB'); nah(dry(OBEN)-ret(OBEN,100),dz(r'etwa ([\d,]+) dB leiser als DRY'),.15,'WET ganz rechts leiser als DRY')
L=[(x,ret(OBEN,x)) for x in np.arange(5,100,.25)]; zi=lambda t,co=OBEN:min(np.arange(5,100,.25),key=lambda x:abs(ret(co,x)-t))
nah(lastR(OBEN,zi(-10)),dz(r'−10 dB \| etwa (\d+) Ω'),40,'Last bei -10 dB','Ω'); nah(lastR(OBEN,zi(-20)),dz(r'−20 dB \| etwa (\d+) Ω'),25,'Last bei -20 dB','Ω'); nah(lastR(OBEN,0),dz(r'ganz links \| (\d+) Ω'),3,'Last ganz links','Ω'); ck(min(lastR(UNTEN,x) for x in range(0,101,5))>SCHALT['last_ohm']['-20'],'Last COARSE -20 dB ueber 20 kΩ')
nah(zi(-20),dz(r'nur etwa (\d+) bis \d+ %'),1,'-20 dB bei','%'); nah(zi(-10),dz(r'nur etwa \d+ bis (\d+) %'),1,'-10 dB bei','%'); nah(zi(-40,UNTEN),dz(r'auf etwa (\d+) bis \d+ %'),1.5,'-40 dB bei COARSE -20','%'); nah(zi(-34,UNTEN),dz(r'auf etwa \d+ bis (\d+) %'),1.5,'-34 dB bei COARSE -20','%')
v=[dry(OBEN,UNTEN,r)-dry(OBEN,OBEN,r) for r in (150,300,600)]; ck(.3<v[0]<1.3 and v[2]<2.5,'Zusatzverlust SEND ON 150/300/600 Ω',str([round(x,2) for x in v])); v=max(dry(OBEN,UNTEN,r,zs=1500)-dry(OBEN,OBEN,r,zs=1500) for r in (150,200)); ck(v<1.3+.05,'Anforderungen: Mikrofon hoechstens 1,3 dB',f'{v:.2f}'); v=dry(OBEN,UNTEN,600,zs=1500)-dry(OBEN,OBEN,600,zs=1500); ck(v<=2.45,'Anforderungen: 600 Ω an 1,5-kΩ-Eingang hoechstens 2,4 dB',f'{v:.2f}')
d6=rd('3_Dokumentation/6_Alternativen.md')
for r,a,l in [(int(m[1]),z(m[2]),int(m[3])) for m in re.finditer(r'^\| \**(\d+) Ω[^|]*\| (−[\d,]+) dB \| (\d+) Ω',d6,re.M)]: e={'R18':r,'R19':r}; nah(ret(OBEN,100,res=e),a,.06,f'Alternativen R18 {r} Ω rechts'); nah(lastR(OBEN,0,e),l,3,f'Alternativen R18 {r} Ω Last','Ω')
nah((28/9620)**2*4700,.04,.002,'Schutz Nr. 5: Leistung R7 bei 28 V','W'); nah(1e3/(2*math.pi*50*22e-3),145,1,'C2 bei 50 Hz','Ω'); nah(1/(2*math.pi*1e6*1e-8),16,.2,'C1 bei 1 MHz','Ω'); nah(115*2*math.pi*50*4.4e-9*1e3,.16,.005,'Strom ohne Schutzleiter','mA'); nah(.7746*10**(24/20)*2**.5/2,8.7,.05,'+24 dBu Spitze je Leitung','V')
# Ansicht: Formel gegen Rechnung, alle Knopfstellungen
an=rd('2_Quelldateien/Gehaeuse/ansicht.html'); K=eval(re.search(r'const KURVE=(\[\[.*?\]\]);',an)[1]); ck(tuple(map(tuple,K))==KU,'Ansicht: Kennlinie 15A'); ab=0
for co,add in ((OBEN,0),(UNTEN,2e4)):
    for x in range(0,101,2): rv=max(10,100*np.interp(x,*zip(*K))); P=1/(1/rv+1/2808); ab=max(ab,abs(db(P/(P+750+add))-ret(co,x)))
ck('p/(p+750+(stand.SW4?2e4:0))' in an and ab<.6,'Ansicht: Pegelformel weicht von der Rechnung hoechstens ab um',f'{ab:.2f} dB')
ck("SW5:['0 dB','−34 dB, LINE → MIC'],SW4:['0 dB','−20 dB'],SW3:['ON','OFF'],SW1:['DRY','WET']" in an,'Ansicht: Stellungsnamen (0 = Hebel oben oder links)')
# Beschriftung der Front gegen Kontakte
v=rd('2_Quelldateien/Gehaeuse/beschriftung/vorne.svg'); T=[(m[3],float(m[1]),float(m[2])) for m in re.finditer(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>([^<]+)</text>',v)]
SB=PB[PLATINEN[0]].GetBoardEdgesBoundingBox(); S={r:(mm(F[r].GetPosition().x-SB.GetCenter().x)+AUSSEN['B']/2,mm(F[r].GetPosition().y)-60+3) for r in ('SW1','SW3','SW4','SW5','RV1')}
def ri(sw,txt): c=S[sw]; t=min((t for t in T if t[0]==txt),key=lambda t:math.dist(t[1:],c)); y=t[2]-1; return (LINKS if t[1]<c[0] else RECHTS) if sw=='SW1' else (OBEN if y<c[1] else UNTEN)
for sw,txt,a in (('SW5','0 dB',{('IN2','INR2'),('IN3','INR3')}),('SW5','−34 dB',{('IN2','PI2'),('IN3','PI3')}),('SW4','0 dB',{('A2','RTN2'),('A3','RTN3')}),('SW4','−20 dB',{('A2','B2'),('A3','B3')}),('SW3','ON',{('SND2','IN2'),('SND3','IN3')}),('SW3','OFF',{('SND2','LOOP_GND'),('SND3','LOOP_GND')}),('SW1','DRY',{('OUT2','IN2'),('OUT3','IN3')}),('SW1','WET',{('OUT2','RO2'),('OUT3','RO3')})): ck(set(kontakt(sw,ri(sw,txt)))==a,f'Front: Hebel auf {txt} ({sw}) schliesst {sorted(a)}')
l=[t for t in T if t[0]=='−37 dB'][0]; r=[t for t in T if t[0]=='−3 dB'][0]; ck(l[1]<S['RV1'][0]<r[1] and N('RV1','1')=='RO3' and pos('RV1','1')[0]<pos('RV1','3')[0],'Front: FINE links leise, rechts laut')
o=rd('2_Quelldateien/Gehaeuse/beschriftung/oben.svg'); ck('MIC / LINE LEVEL ONLY' in o and 'NO POWER AMP OUTPUTS · NO 48V' in o,'Warnung auf der Oberseite')
# Brummen: 1 mV / 50 Hz zwischen den Geraetemassen, unsymmetrisches Geraet an RETURN (Ring auf Schaft)
d9=rd('3_Dokumentation/9_Brummen.md')
def brumm(co,zl,rs): V=loes(netz(OBEN,co,OBEN,RECHTS,100)+last('OUTPUT',zl)+last('SEND',3000)+[(jn('RETURN','2'),jn('RETURN','1'),1/rs),(jn('RETURN','3'),jn('RETURN','1'),1e3)],q('INPUT',0)+[(jn('RETURN','1'),'GND',1e-3,.01)],50); return abs(V(jn('OUTPUT','2'))-V(jn('OUTPUT','3')))*1e6
m=re.search(r'Mono-Klinke \| ca\. (\d+) µV',d9); nah(brumm(OBEN,3000,1000),z(m[1]) if m else 0,15,'Geraete: Brummen Pedal, COARSE 0 dB','µV')
m=re.search(r'Mono-Klinke \| ca\. \d+ µV \| ca\. (\d+) µV',d9); nah(brumm(UNTEN,3000,1000),z(m[1]) if m else 0,1,'Geraete: Brummen Pedal, COARSE -20 dB','µV')
m=re.search(r'am Line-Eingang gerechnet etwa (\d+) bis (\d+) µV je 1 mV',d9); nah(brumm(OBEN,20000,1000),z(m[1]) if m else 0,12,'Anforderungen: Cinch, Line-Eingang 20 kΩ','µV'); nah(brumm(OBEN,10000,1000),z(m[2]) if m else 0,12,'Anforderungen: Cinch, Line-Eingang 10 kΩ','µV')
# Stereo-Eingang (Spitze = links, Ring = rechts, je 10 kOhm gegen Schaft) mit Stereokabel an SEND oder OUTPUT
d3=rd('3_Dokumentation/3_Geraete.md')
for j in ('SEND','OUTPUT'):
    V=loes(netz(OBEN,OBEN,OBEN,LINKS,100)+[(jn(j,k),jn(j,'1'),1e-4) for k in '23']+last('OUTPUT' if j=='SEND' else 'SEND',3000),q('INPUT',.005)+q('RETURN',0),1000); l,r=[V(jn(j,k))-V(jn(j,'1')) for k in '23']
    aus=db((l+r)/l); warn=any(re.search(r'Stereo-?[Ee]ing(a|ä)ng',z_) and (j in z_) for z_ in (rm+d3).splitlines())
    ck(aus>-20 or warn,f'Stereo-Eingang an {j}: Doku warnt davor',f'links {abs(l)*1e3:.2f} mV, rechts gegenphasig, Mono-Summe {aus:.0f} dB; Warnung in README/Geraete: {warn}')
rm_=open(R+'/README.md',encoding='utf8').read(); m=re.search(r'\| Gehäuse \| (\d+) × (\d+) × (\d+) mm',rm_); ck(m and [int(v) for v in m.groups()]==[AUSSEN[k] for k in 'BHT'],'README nennt die Groesse des Gehaeuses')
for n,b_ in PB.items():
    q=b_.GetBoardEdgesBoundingBox(); m=re.search(rf'\| {n} [^|]*\| (\d+) × (\d+) mm, ([\d,]+) mm dick',rm_); ck(m and [int(m[1]),int(m[2])]==[round(mm(q.GetWidth())),round(mm(q.GetHeight()))] and abs(float(m[3].replace(',','.'))-mm(b_.GetDesignSettings().GetBoardThickness()))<.01,f'README nennt die Groesse der {n}')
print(f'ERGEBNIS: {nf} FEHLER'); sys.exit(bool(nf))
