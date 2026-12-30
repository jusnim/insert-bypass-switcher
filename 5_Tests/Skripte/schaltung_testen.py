"""Prueft die Schaltung so, wie sie in der KiCad-Platine steht.
python3 schaltung_testen.py platine.kicad_pcb bericht.md     (braucht pcbnew, numpy, ngspice)"""
import sys,itertools,subprocess,re,os,tempfile,numpy as np
from concurrent.futures import ThreadPoolExecutor
import pcbnew
P={}; WERT={}
for f in pcbnew.LoadBoard(sys.argv[1]).GetFootprints():
    WERT[f.GetReference()]=f.GetValue()
    for q in f.Pads():
        if q.GetNumber(): P.setdefault(f.GetReference(),{})[q.GetNumber()]=q.GetNetname()
VAL={'R1':10e3,'R2':10e3,'R4':100,'R7':4700,'R8':4700,'R9':220,'R10':22e3,'R11':22e3,'R12':22e3,'R13':22e3,'R14':10,'R15':10,'R16':10,'R17':10,'R18':300,'R19':300}
ohmwert=lambda s:float(re.sub('[kR]','.',s).rstrip('.'))*(1e3 if 'k' in s else 1)   # 4k7 -> 4700
for r_ in VAL: assert abs(ohmwert(WERT[r_])-VAL[r_])<1e-6,f'{r_}: Platine {WERT[r_]}, Test {VAL[r_]}'
CAP={'C1':10e-9,'C2':22e-6,'C3':22e-6,'C4':22e-6,'C5':22e-6}; ESR=1.2; POT=10000
TOL={**{r:.01 for r in VAL},**{r:.001 for r in ('R1','R2')},'RV':.2,**{c:.02 for c in CAP},'C1':.1}   # C2 bis C5 gemessen und hoechstens 4 % auseinander
REST=10   # Restwiderstand am linken Anschlag, Hoechstwert laut CTR-Datenblatt
# R09542N0: Kennlinien 10A, 15A (dieses Poti) und 25A, abgelesen aus dem CTR-Datenblatt S. 4: Drehweg in % -> Wert in %. Die ersten und letzten 5 % des Wegs sind tot
KURVE={.10:((0,0),(5,0),(12,.6),(15,.75),(18,.9),(20,1.3),(22,1.7),(25,2.1),(28,2.8),(30,3.2),(33,3.9),(36,4.8),(40,6.1),(45,7.7),(50,10),(60,17.3),(70,33),(80,60),(90,86),(95,100),(100,100)),
 .15:((0,0),(5,0),(12,1.1),(15,1.4),(18,1.7),(20,2),(22,2.6),(25,3.8),(28,5.2),(30,6.3),(33,7.3),(36,8.5),(40,10),(45,12.1),(50,15),(55,17.7),(60,22.5),(65,28.3),(70,38.5),(75,50.4),(80,63),(85,74.8),(90,87),(95,100),(100,100)),
 .25:((0,0),(5,0),(12,2.5),(15,3.6),(18,4.7),(22,6.7),(25,8.5),(28,10.3),(33,14.1),(36,16.3),(40,19),(50,25),(60,34),(70,50),(80,70),(90,90),(95,100),(100,100)),
 .50:((0,0),(5,0),(95,100),(100,100))}
def taper(k,mitte=.15):   # mitte = Wert bei halber Drehung, dazwischen wird gemittelt
    m=sorted(KURVE); w=[np.interp(100*k,*zip(*KURVE[a]))/100 for a in m]; return float(np.interp(mitte,m,w))
# Hebelstellung -> geschlossene Kontakte (Hebel zeigt vom geschlossenen Kontakt weg)
A=(('1','2'),('4','5')); B=(('2','3'),('5','6'))
SW={'SW5':{'0 dB':A,'-34 dB':B},'SW4':{'0':A,'-20':B},'SW3':{'ON':A,'OFF':B},'SW1':{'INPUT':A,'RETURN':B}}
STATES=[dict(zip(SW,s)) for s in itertools.product(*SW.values())]
def parts(st,fine=1.,v=None,skip=()):
    v={**VAL,**CAP,**(v or {})}; o=[]
    for r in VAL: o.append((r,'R',P[r]['1'],P[r]['2'],v[r]))
    for c in CAP: o.append((c,'C',P[c]['1'],P[c]['2'],v[c]))
    w=v.get('RV',POT); p=P['RV1']   # einfaches Poti quer zwischen den Leitungen: 1 = Ende links, 2 = Schleifer, 3 = Ende rechts
    t=taper(fine,v.get('MITTE',.15)); o+=[('RVu','R',p['1'],p['2'],max(w*t,v.get('REST',REST))),('RVo','R',p['2'],p['3'],max(w*(1-t),.01))]
    for s,k in st.items():
        for i,(a,b) in enumerate(SW[s][k]): o.append((s+'ab'[i],'R',P[s][a],P[s][b],.02))
    return [z for z in o if z[0] not in skip]
J={n:P[j] for n,j in (('INPUT','J1'),('SEND','J2'),('RETURN','J3'),('OUTPUT','J4'))}
def solve(pt,src,f,extra=()):   # src: Liste (Knoten+, Knoten-, Spannung, Innenwiderstand); gibt Knotenspannungen gegen GND
    pt=list(pt)+list(extra); N=sorted({n for z in pt for n in z[2:4]}|{n for s in src for n in s[:2]}-{'GND'}); N=[n for n in N if n!='GND']; ix={n:i for i,n in enumerate(N)}
    Y=np.eye(len(N),dtype=complex)*1e-11; I=np.zeros(len(N),complex)
    def st(a,b,y):
        for p,q in ((a,b),(b,a)):
            if p!='GND':
                Y[ix[p],ix[p]]+=y
                if q!='GND': Y[ix[p],ix[q]]-=y
    for _,k,a,b,v in pt:
        if a!=b: st(a,b,1/v if k=='R' else 1/(ESR+1/(2j*np.pi*f*v)) if v>1e-6 else 2j*np.pi*f*v)
    for a,b,v,r in src:
        st(a,b,1/r)
        if a!='GND': I[ix[a]]+=v/r
        if b!='GND': I[ix[b]]-=v/r
    V=np.linalg.solve(Y,I); return lambda n:0 if n=='GND' else V[ix[n]]
IN=lambda j,r=1500:[(f'L{j}{k}','R',J[j][k],J[j]['1'],r) for k in '23']      # Mikrofoneingang, 3 kOhm
def dev(j,v,r=75): return [(J[j]['2'],J[j]['1'],v/2,r),(J[j]['3'],J[j]['1'],-v/2,r)]
db=lambda x:20*np.log10(max(abs(x),1e-9))
def gain(st,frm,to,f=1000,fine=1.,send_load=True,**k):
    ex=IN('OUTPUT')+(IN('SEND') if send_load else [])
    V=solve(parts(st,fine,**k),dev('INPUT',1. if frm=='INPUT' else 0)+dev('RETURN',1. if frm=='RETURN' else 0),f,ex); return db(V(J[to]['2'])-V(J[to]['3']))
out=[]; bad=[]
def say(s=''): out.append(s)
def check(name,ok,text): out.append(f"| {name} | {text} | {'ok' if ok else '**FEHLER**'} |"); ok or bad.append(name+': '+text)
say('# Testbericht Schaltung\n\nAlle Werte sind aus der Platinendatei berechnet, nicht gemessen. Annahmen: Quelle 150 Ω, Mikrofoneingänge 3 kΩ, FINE 10 kΩ logarithmisch mit 15 % bei halber Drehung, C2 und C3 höchstens 4 % auseinander. Kapazitives Übersprechen ist nicht enthalten.\n')
say('## Pegel bei 1 kHz in allen Schalterstellungen\n\n| INPUT | COARSE | SEND | SOURCE | INPUT → OUTPUT | INPUT → SEND | RETURN → OUTPUT (FINE rechts / Mitte / links) |\n|---|---|---|---|---|---|---|')
fmt=lambda x:'kein Ton' if x<-100 else f'{x:.1f} dB'.replace('.',',').replace('-','−')
G={}
for s in STATES:
    a,b=gain(s,'INPUT','OUTPUT'),gain(s,'INPUT','SEND'); c=[gain(s,'RETURN','OUTPUT',fine=x) for x in (1,.5,0)]
    G[tuple(s.values())]=(a,b,c); say(f"| {s['SW5'].replace('-','−')} | {s['SW4']} dB | {s['SW3']} | {s['SW1']} | {fmt(a)} | {fmt(b)} | {' / '.join(map(fmt,c)) if c[0]>-100 else 'kein Ton'} |".replace('| -','| −'))
say('\n## Prüfungen\n\n| Prüfung | Ergebnis | |\n|---|---|---|')
g=lambda *k:G[k]
check('Bypass nur mit passender Quelle',all((v[0]>-100)==(k[3]=='INPUT') and (v[2][0]>-100)==(k[3]=='RETURN') for k,v in G.items()),'in allen 16 Stellungen kommt am OUTPUT genau die gewählte Quelle an')
check('SEND abschaltbar',all((v[1]>-100)==(k[2]=='ON') for k,v in G.items()),'SEND führt nur bei ON Ton')
S=lambda co,src='RETURN',send='ON':dict(zip(SW,('0 dB',co,send,src)))
x=g('0 dB','0','OFF','INPUT')[0]; check('Verlust INPUT 0 dB',x>-1,fmt(x))
x=g('0 dB','0','ON','INPUT')[0]; check('DRY mit SEND ON',abs(x+1.1)<.2,fmt(x))
x=g('0 dB','0','OFF','INPUT')[0]-g('0 dB','0','ON','INPUT')[0]; check('Zusatzverlust durch SEND ON',.2<x<1.3,fmt(x)+' (erwartet: 0,4 bis 1,3 dB)')
for k in ('ON','OFF'): x=g('-34 dB','0',k,'INPUT')[0]; check(f'INPUT −34 dB, SEND {k}',-36.5<x<-32.5,fmt(x))
for k,W_ in (('0',((0,-37.7),(.25,-10.3),(.5,-5),(1,-2.6))),('-20',((0,-66.4),(.25,-36),(.5,-27),(1,-20.4)))):
    c=[gain(S(k),'RETURN','OUTPUT',fine=x) for x,_ in W_]; check(f'FINE bei COARSE {k} dB'.replace('-','−'),all(abs(a-b)<.7 for a,(_,b) in zip(c,W_)),', '.join(f'{100*x:.0f} %: {fmt(a)}' for a,(x,_) in zip(c,W_)))
# FINE von Hand: groesste Aenderung bei 2 Grad Drehung im nutzbaren Bereich, auch mit den Grenzkurven des Datenblatts
for c,lo in (('0',-20),('-20',-50)):
    m=0; mono=True
    for q in (.1,.15,.25):   # jeder Startwinkel in Schritten von 0,25 Grad
        L_=[gain(S(c),'RETURN','OUTPUT',fine=x/1200,v={'MITTE':q}) for x in range(1201)]; mono&=all(b-a>-.001 for a,b in zip(L_,L_[1:])); m=max(m,*(b-a for a,b in zip(L_,L_[8:]) if a>=lo))
    check(f'FINE einstellbar, COARSE {c} dB'.replace('-','−'),mono and m<3,f'wird nach rechts nie leiser; oberhalb von {lo} dB höchstens {m:.1f} dB je 2° Drehung, auch im ungünstigsten Fall der Kennlinie'.replace('.',',').replace(' -',' −'))
ht=re.search(r'const KURVE=(\[\[.*?\]\]);',open(os.path.dirname(os.path.abspath(__file__))+'/../../4_Quelldateien/Gehaeuse/ansicht.html').read()); check('3D-Ansicht rechnet mit derselben Kennlinie',ht and tuple(map(tuple,eval(ht[1])))==KURVE[.15],f'{len(KURVE[.15])} Stützstellen')
w=0
for s in STATES:
    for fr in ('INPUT','RETURN'):
        r=gain(s,fr,'OUTPUT')
        if r>-100: w=max(w,*(abs(gain(s,fr,'OUTPUT',f)-r) for f in (20,50,100,5000,20000)))
check('Frequenzgang 20 Hz bis 20 kHz',w<1,f'größte Abweichung {w:.2f} dB'.replace('.',','))
# Polaritaet
pol=all(np.real(solve(parts(s),dev(fr,1.),1000,IN('OUTPUT')+IN('SEND')+[(f'x{k}','R',J[o]['23'[k]] if 0 else J[o][str(k+2)],J[o]['1'],75) for k in (0,1)])(J['OUTPUT']['2']))>0 for s in STATES for fr,o in (('INPUT','RETURN'),('RETURN','INPUT')) if s['SW1']==fr) and all(np.real(solve(parts(s),dev('INPUT',1.),1000,IN('OUTPUT')+IN('SEND'))(J['SEND']['2']))>0 for s in STATES if s['SW3']=='ON')
check('Phase',pol,'Pin 2 bleibt Pin 2, nichts wird verpolt')
# Brummen: Stoerspannung zwischen LOOP_GND und GND
rng=np.random.default_rng(1); NOM={**VAL,**CAP,'RV':POT}; STREU=lambda:{k:NOM[k]*(1+rng.uniform(-t,t)) for k,t in TOL.items()}
PEDAL=[(J['RETURN']['2'],'LOOP_GND',0,1000),(J['RETURN']['3'],'LOOP_GND',0,.02)]   # Mono-Klinke, Ausgang 1 kOhm: Pin 3 liegt auf Masse
def hum(s,vals,fine=1.,ret=None):
    V=solve(parts(s,fine,vals),dev('INPUT',0)+(ret or dev('RETURN',0))+[('LOOP_GND','GND',.001,.1)],50,IN('OUTPUT')+IN('SEND')); return abs(V(J['OUTPUT']['2'])-V(J['OUTPUT']['3']))*1e6
def brumm(c,ret=None):
    h={x:np.percentile([hum(S(c),STREU(),x,ret) for _ in range(200)],95) for x in (0,.1,.25,.5,.75,1)}; x=max(h,key=h.get); return h[x],x
for n,c,ret,lim in (('Brummen auf RETURN, COARSE 0 dB','0',None,5),('Brummen auf RETURN, COARSE −20 dB','-20',None,1),('Brummen mit Pedal (Mono-Klinke, 1 kΩ), COARSE −20 dB','-20',PEDAL,10)):
    h,x=brumm(c,ret); check(n,h<lim,f'1 mV Störung zwischen den Massen → 95 % unter {h:.1f} µV in der ungünstigsten Stellung von FINE ({100*x:.0f} %). Grenze {lim} µV'.replace('.',',',1))
alt=dict(TOL); TOL.update({c:.2 for c in ('C2','C3','C4','C5')})
for c,lim in (('0',35),('-20',5)): h,x=brumm(c); check(f'Brummen, Elkos ungeprüft (±20 %), COARSE {c} dB'.replace('-','−'),h<lim,f'95 % unter {h:.1f} µV. Grenze {lim} µV'.replace('.',',',1))
TOL.update(alt)
h=max(hum(S('0','INPUT','OFF'),STREU()) for _ in range(100)); check('Brummen im Bypass, SEND OFF',h<5,f'höchstens {h:.2f} µV'.replace('.',','))
def last(c,x):   # Widerstand, den das Geraet an RETURN sieht, Poti ohne Restwiderstand
    V=solve(parts(S(c),x,{'REST':.01}),[(J['RETURN']['2'],J['RETURN']['3'],1.,1.)]+dev('INPUT',0),1000,IN('OUTPUT')+IN('SEND')); d=abs(V(J['RETURN']['2'])-V(J['RETURN']['3'])); return d/(1-d)
for c,lim in (('0',600),('-20',20000)): x=min(last(c,k/20) for k in range(21)); check(f'Last an RETURN, COARSE {c} dB'.replace('-','−'),x>=lim,f'mindestens {x:.0f} Ω. Grenze {lim} Ω')
V=solve(parts(S('0'),0,{'REST':.01}),dev('RETURN',7.75)+dev('INPUT',0),1000,IN('OUTPUT')+IN('SEND')); x=max(abs(V(P[r_]['1'])-V(P[r_]['2']))**2/VAL[r_] for r_ in ('R18','R19')); check('Leistung R18 und R19',x<.125,f'{1000*x:.0f} mW bei +20 dBu an RETURN, COARSE 0 dB, FINE ganz links. Grenze 125 mW')
def pot(dbu):   # groesste Leistung im Poti ueber den ganzen Drehweg in mW
    m=0
    for x in range(101): V=solve(parts(S('0'),x/100),dev('RETURN',.7746*10**(dbu/20),.1)+dev('INPUT',0),1000,IN('OUTPUT')+IN('SEND')); m=max(m,abs(V(P['RV1']['1'])-V(P['RV1']['2']))**2/max(POT*taper(x/100),REST)*1e3)
    return m
x=pot(4); check('Leistung FINE',x<2,f'höchstens {x:.1f} mW bei dauerhaft +4 dBu an RETURN, COARSE 0 dB, Quelle fast 0 Ω; bei +16 dBu {pot(16):.0f} mW. Grenze 2 mW, weniger als ein Zehntel des Datenblattwerts (25 mW), weil der Strom weit links nur durch einen kleinen Teil der Bahn fließt'.replace('.',',',1))
# Gleichstromwiderstaende fuer das Multimeter
def ohm(s,a,b,fine=1.):
    pt=[z for z in parts(s,fine) if z[1]=='R']; V=solve(pt,[(a,b,1.,1.)],1e-6); d=np.real(V(a)-V(b)); return d/(1-d)
say('\n## Sollwerte für das Multimeter (Box ohne Kabel)\n\nEin Multimeter zeigt an D1 bis D8 bei kleiner Messspannung nichts an, deshalb sind die Dioden nicht enthalten.\n\n| Messung | Schalter | Soll |\n|---|---|---|')
S=lambda *k:dict(zip(SW,k)); i,rt,o_,sd=J['INPUT'],J['RETURN'],J['OUTPUT'],J['SEND']
for n,s,a,b,f in (('LOOP_GND gegen GND','beliebig',sd['1'],i['1'],1),('INPUT Pin 2 gegen Pin 3','INPUT −34 dB, SEND ON, SOURCE INPUT',i['2'],i['3'],1),('INPUT Pin 2 gegen Pin 1','INPUT 0 dB, SEND ON, SOURCE INPUT',i['2'],i['1'],1),('INPUT Pin 2 gegen Pin 1','INPUT 0 dB, SEND ON, SOURCE RETURN',i['2'],i['1'],1),('RETURN Pin 2 gegen Pin 3','COARSE −20, FINE rechts, SOURCE RETURN',rt['2'],rt['3'],1),('RETURN Pin 2 gegen Pin 3','COARSE −20, FINE links, SOURCE RETURN',rt['2'],rt['3'],0)):
    k=S('-34 dB' if '−34 dB' in s else '0 dB','-20' if '20' in s else '0','ON','RETURN' if 'SOURCE RETURN' in s else 'INPUT'); r=ohm(k,a,b,f); say(f'| {n} | {s} | '+(f'{r/1000:.1f} kΩ'.replace('.',',') if r>999 else f'{r:.0f} Ω')+' |')
say('| SEND und OUTPUT, Pin 2 oder 3 gegen Pin 1 | beliebig | kein fester Wert, Elkos laden sich auf |')
# Einzelfehler
say('\n## Ein Bauteil fällt aus\n\nVerglichen wird der Bypass (INPUT 0 dB, SEND ON, SOURCE INPUT) und der Weg über RETURN (COARSE −20 dB, FINE rechts). Aufgeführt sind nur Fehler, die mehr als 1 dB ändern.\n\n| Bauteil | Fehler | Bypass | RETURN |\n|---|---|---|---|')
s1,s2=S('0 dB','0','ON','INPUT'),S('0 dB','-20','ON','RETURN'); b1,b2=gain(s1,'INPUT','OUTPUT'),gain(s2,'RETURN','OUTPUT'); TV={d:(P[d]['1'],P[d]['2']) for d in ('D5','D6','D7','D8')}
def fault(ref,kind):
    r=[]
    for s,fr in ((s1,'INPUT'),(s2,'RETURN')):
        pt=parts(s,1.,skip=(ref,) if kind=='offen' else ())
        if kind!='offen': n=TV.get(ref) or (P[ref]['1'],P[ref]['2']); pt.append(('X','R',*n,.05))
        V=solve(pt,dev('INPUT',fr=='INPUT')+dev('RETURN',fr=='RETURN'),1000,IN('OUTPUT')+IN('SEND')); r.append(db(V(J['OUTPUT']['2'])-V(J['OUTPUT']['3'])))
    return r
for ref in list(VAL)+list(CAP)+list(TV):
    for kind in ('offen','Kurzschluss'):
        if ref in TV and kind=='offen': continue
        r=fault(ref,kind); d=(r[0]-b1,r[1]-b2)
        if max(map(abs,d))>1: say(f"| {ref} | {kind} | "+' | '.join('unverändert' if abs(x)<=1 else f'{x:+.1f} dB'.replace('.',',').replace('-','−') for x in d)+' |')
# 48 V
def spice(job):
    jack,s,fine=job; L=['* 48V']; n=lambda x:x.lower().replace('-','m')
    for ref,k,a,b,v in parts(s,fine):
        if a==b: continue
        if k=='C' and v>1e-6: L+=[f'C{ref} {n(a)} q{ref} {v}',f'Re{ref} q{ref} {n(b)} {ESR}']
        else: L.append(f'{k}{ref} {n(a)} {n(b)} {v}')
    for d in TV: L+=[f'DA{d} m{d} {n(TV[d][0])} dz',f'DB{d} m{d} {n(TV[d][1])} dz',f'Rm{d} m{d} 0 1g']
    for d in ('D1','D2','D3','D4'): L.append(f'D{d} {n(P[d]["2"])} {n(P[d]["1"])} dn')
    for j in J:
        for k in '23':
            if j==jack: L+=[f'R48{k} p{k} {n(J[j][k])} 6.8k',f'V48{k} p{k} {n(J[j]["1"])} PWL(0 0 1m 48)',f'S{k} {n(J[j][k])} {n(J[j]["1"])} c 0 sw']
            else: L.append(f'Rl{j}{k} {n(J[j][k])} {n(J[j]["1"])} {100 if j in ("INPUT","RETURN") else 1500}')
    m=[]
    for j in J:
        if j!=jack:
            for k in '23': m+=[f'let x{j}{k}=v({n(J[j][k])})'+('' if J[j]['1']=='GND' else f'-v({n(J[j]["1"])})'),f'meas tran n{j}{k} min x{j}{k}',f'meas tran p{j}{k} max x{j}{k}']
    for c in ('C2','C3','C4','C5'): m+=[f'let u{c}=v({n(P[c]["1"])})-v(q{c})',f'meas tran r{c} min u{c}']
    for r in ('R14','R15','R16','R17'): m+=[f'let w{r}=(v({n(P[r]["1"])})-v({n(P[r]["2"])}))^2/10',f'meas tran w{r} max w{r}']
    L=[l.replace(' gnd',' 0') for l in L]; m=[l.replace('v(gnd)','0') for l in m]
    L+=['Rc g0 0 1','Vc c 0 PWL(0 0 2 0 2.00001 1)','.model sw sw(vt=.5 ron=.05 roff=100meg)','.model dz d(is=1e-14 rs=.3 bv=18.5 ibv=1m)','.model dn d(is=1e-9 n=1.8 rs=.03 bv=1000)','.options method=gear gmin=1e-10','.tran 100u 2.02 0 1m','.control','run',*m,'quit','.endc','.end']
    fd,f=tempfile.mkstemp('.cir'); os.write(fd,'\n'.join(L).encode()); os.close(fd)
    try: t=subprocess.run(['ngspice','-b',f],capture_output=True,text=True,timeout=40,stdin=subprocess.DEVNULL).stdout
    except subprocess.TimeoutExpired: t=''
    os.unlink(f); return jack,s,{k.lower():float(v) for k,v in re.findall(r'^(\w+)\s+=\s+(\S+) at',t,re.M)}
jobs=[(j,s,x) for j in J for s in STATES for x in (0,.5,1)]
with ThreadPoolExecutor(5) as ex: R=list(ex.map(spice,jobs))
say('\n## 48 V an einer Buchse, danach Kurzschluss von Pin 2 und 3 nach Pin 1\n\nJe 16 Schalterstellungen mit FINE links, Mitte und rechts, schlimmster Wert. TVS mit 18,5 V Durchbruch (oberes Ende) und Elkos mit 1,2 Ω Innenwiderstand. Leiten die TVS früher und haben die Elkos weniger, werden es an R14 bis R17 etwa 80 W (OUTPUT) und 210 W (SEND).\n\n| 48 V an | Spitze an Gerät an INPUT oder RETURN | Spitze an Gerät an SEND oder OUTPUT | größte falsche Polung C2 bis C5 | Spitzenleistung R14 bis R17 |\n|---|---|---|---|---|')
miss=sum(1 for r in R if len(r[2])<20)
for j in J:
    q=[r[2] for r in R if r[0]==j and r[2]]; pk=lambda names:max((abs(d.get(a+n+k,0)) for d in q for n in names if n!=j for a in 'np' for k in '23'),default=0)
    q=[{k.lower():v for k,v in d.items()} for d in q]; pk=lambda names:max((abs(d.get((a+n+k).lower(),0)) for d in q for n in names if n!=j for a in 'np' for k in '23'),default=0)
    rv=max(0,-min(d.get('rc%d'%c,0) for d in q for c in (2,3,4,5))); pw=max(d.get('wr%d'%r,0) for d in q for r in (14,15,16,17))
    a,b=pk(('INPUT','RETURN')),pk(('SEND','OUTPUT')); say(f'| {j} | {a:.0f} V | {b:.0f} V | {rv:.0f} V | {pw:.0f} W |')
    if a>{'INPUT':.5,'SEND':19.5,'RETURN':.5,'OUTPUT':21.5}[j] or b>19.5: bad.append(f'48 V an {j}: {a:.1f} V und {b:.1f} V an den Geraeten, mehr als erlaubt')
say(f'\nAusgewertete Simulationen: {len(R)-miss} von {len(R)}.')
if miss: bad.append(f'{miss} Simulationen ohne Ergebnis')
say('\n## Ergebnis\n\n'+('Alle Prüfungen bestanden.' if not bad else 'Auffällig:\n\n'+'\n'.join('- '+b for b in bad)))
open(sys.argv[2],'w').write('\n'.join(out)+'\n'); print('\n'.join(out)); sys.exit(bool(bad))
