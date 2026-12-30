"""Rechnet alle Schalterstellungen mit allen Geraetearten durch und prueft, ob das Multimeter Aufbaufehler findet.
python3 szenarien_testen.py ordner_mit_platinen bericht.md     (braucht pcbnew, numpy, ngspice)"""
import sys,os,itertools,subprocess,tempfile,re,collections
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); q=open(H+'/schaltung_testen.py').read(); exec(q[:q.index('out=[]; bad=[]')])   # gleiche Schaltung, gleicher Rechenkern
out=[]; bad=[]; ZAHL=collections.Counter()
say=lambda s='':out.append(s)
def check(n,ok,t): out.append(f"| {n} | {t} | {'ok' if ok else '**FEHLER**'} |"); ok or bad.append(n+': '+t)
def info(n,t): out.append(f'| {n} | {t} | Info |')
de=lambda s:re.sub(r'(?<![\w])-(?=\d)','−',re.sub(r'(?<=\d)\.(?=\d)',',',str(s)))
CTVS=1e-9; CSW=2e-12          # Annahmen: Schutzdiode 1 nF, offener Schaltkontakt, Leiterbahnen und Folienkabel zusammen 2 pF
def rest(st):                # was der Grundtest weglaesst: Kapazitaeten von Dioden, Schaltern und benachbarten Leitungen
    o=[('Ct'+d,'C',P[d]['1'],P[d]['2'],CTVS) for d in ('D5','D6','D7','D8')]
    for s,k in st.items():
        for a,b in SW[s][next(x for x in SW[s] if x!=k)]: o.append(('Co'+s+a,'C',P[s][a],P[s][b],CSW))
    return o+[('Cn','C',J['RETURN']['2'],P['SW1']['2'],CSW)]          # ungleich: nur eine der beiden Leitungen
def ein(j,v,r,art='sym'):    # Geraet als Quelle
    a,b,c=J[j]['2'],J[j]['3'],J[j]['1']
    return [(a,c,v/2,r/2),(b,c,-v/2,r/2)] if art=='sym' else [(a,c,v,r),(b,c,0,.02)] if art=='mono' else [(a,c,v,r/2),(b,c,0,r/2)]
def aus(j,r,art='sym',c=1e-9):   # Geraet als Ziel mit 10 m Kabel
    a,b,g=J[j]['2'],J[j]['3'],J[j]['1']; o=[('K'+j+x,'C',x,g,c) for x in (a,b)]
    if r is None: return o
    return o+([('M'+j+x,'R',x,g,r/2) for x in (a,b)] if art=='sym' else [('L'+j,'R',a,g,r),('M'+j,'R',b,g,.02)] if art=='mono' else [('L'+j,'R',a,g,r)])
QI={'Mikrofon 150 Ω':(150,'sym'),'Mikrofon 600 Ω':(600,'sym'),'Line symmetrisch 100 Ω':(100,'sym'),'Line, nur Pin 2 aktiv':(200,'halb'),'Keyboard Mono-Klinke 1 kΩ':(1000,'mono'),'Handy 30 Ω':(30,'mono')}
QR={'Interface symmetrisch 100 Ω':(100,'sym'),'Interface, nur Pin 2 aktiv':(200,'halb'),'Röhrengerät 600 Ω':(600,'sym'),'Cinch 1 kΩ':(1000,'mono'),'Pedal 1 kΩ':(1000,'mono'),'Pedal 10 kΩ':(10000,'mono')}
ZO={'Mikrofoneingang 1,2 kΩ':(1200,'sym'),'Mikrofoneingang 3 kΩ':(3000,'sym'),'Line 20 kΩ':(20000,'sym'),'Line Mono, Ring offen':(10000,'offen'),'Mono-Kabel 10 kΩ':(10000,'mono')}
erlaubt=lambda a:ZO[a[4]][1]=='sym' and (QR[a[3]][1]=='sym' or 'nur Pin 2' in a[3] or a[0]['SW4']=='-20' or 'Cinch' in a[3] and a[4]=='Line 20 kΩ' and a[1]==1)   # laut Anleitung
ZS={'nichts':(None,'sym'),'Mikrofoneingang 1,5 kΩ':(1500,'sym'),'Line 20 kΩ':(20000,'sym'),'Pedal, Ring offen':(500000,'offen')}
FQ=(20,100,1000,10000,20000)
def fall(a):                 # eine Stellung, ein Geraetesatz -> Pegel am Ausgang fuer beide Quellen
    st,x,i,r,o,s=a; pt=parts(st,x)+rest(st); ex=aus('OUTPUT',*ZO[o])+aus('SEND',*ZS[s]); e=[]; kalt=J['OUTPUT']['3' if ZO[o][1]=='sym' else '1']   # unsymmetrische Geraete hoeren Pin 2 gegen Pin 1
    for vi,vr in ((1.,0),(0,1.)):
        l=[]
        for f in FQ: V=solve(pt,ein('INPUT',vi,*QI[i])+ein('RETURN',vr,*QR[r]),f,ex); l.append(db(V(J['OUTPUT']['2'])-V(kalt)))
        e.append(l)
    return a,e
def spice_ac(a):             # dieselbe Schaltung noch einmal mit ngspice
    st,x,fr=a; n=lambda s:'0' if s=='GND' else s.lower(); L=['* ac']
    pt=parts(st,x)+rest(st)+aus('OUTPUT',3000)+aus('SEND',1500)
    for i,(nm,k,p,m,v) in enumerate(pt):
        if p==m: continue
        if k=='C' and v>1e-6: L+=[f'C{i} {n(p)} q{i} {v}',f'RE{i} q{i} {n(m)} {ESR}']
        else: L.append(f'{k}{i} {n(p)} {n(m)} {v}')
    for i,(p,m,v,r) in enumerate(ein('INPUT',float(fr=='INPUT'),150)+ein('RETURN',float(fr=='RETURN'),100)): L+=[f'VS{i} s{i} {n(m)} DC 0 AC {v}',f'RS{i} s{i} {n(p)} {r}']
    a2,b2=n(J['OUTPUT']['2']),n(J['OUTPUT']['3'])
    L+=['.ac lin 1 20 20','.control']+[z for f in FQ for z in (f'ac lin 1 {f} {f}',f'let w=vdb({a2},{b2})','print w')]+['quit','.endc','.end']
    fd,fn=tempfile.mkstemp('.cir'); os.write(fd,'\n'.join(L).encode()); os.close(fd); t=subprocess.run(['ngspice','-b',fn],capture_output=True,text=True,timeout=40,stdin=subprocess.DEVNULL).stdout; os.unlink(fn)
    w=[float(z) for z in re.findall(r'^w = (\S+)',t,re.M)]; e=[]
    for f in FQ: V=solve(parts(st,x)+rest(st),ein('INPUT',float(fr=='INPUT'),150)+ein('RETURN',float(fr=='RETURN'),100),f,aus('OUTPUT',3000)+aus('SEND',1500)); e.append(db(V(J['OUTPUT']['2'])-V(J['OUTPUT']['3'])))
    return max([abs(p-m) for p,m in zip(w,e) if max(p,m)>-100]+[0]) if len(w)==5 else 999   # darunter nur Rundungsreste
# ------------------------------------------------------------- Aufbaufehler und Multimeter
TA={}                        # Messungen: Name -> (Knoten, Knoten, Stellung, FINE)
def stell(i,c,s,o): return dict(zip(SW,(i,c,s,o)))
def mess(n,a,b,st,x=1.): TA[n]=(a,b,st,x)
I_,R_,S_,O_=(lambda k:('INPUT',k)),(lambda k:('RETURN',k)),(lambda k:('SEND',k)),(lambda k:('OUTPUT',k))
G0=stell('0 dB','0','ON','INPUT')
mess('RETURN 1 – INPUT 1',R_('1'),I_('1'),G0)
mess('SEND 1 – INPUT 1',S_('1'),I_('1'),G0)
mess('OUTPUT 1 – INPUT 1',O_('1'),I_('1'),G0)
for p in '23':
    mess(f'INPUT {p} – INPUT 1, 0 dB, SEND ON, DRY',I_(p),I_('1'),G0); mess(f'INPUT {p} – INPUT 1, 0 dB, SEND ON, WET',I_(p),I_('1'),stell('0 dB','0','ON','RETURN'))
    mess(f'INPUT {p} – INPUT 1, 0 dB, SEND OFF, WET',I_(p),I_('1'),stell('0 dB','0','OFF','RETURN'))
    mess(f'RETURN {p} – OUTPUT 1, COARSE 0 dB, WET, FINE rechts',R_(p),O_('1'),stell('0 dB','0','ON','RETURN'))
mess('INPUT 2 – INPUT 3, −34 dB, SEND ON, DRY',I_('2'),I_('3'),stell('-34 dB','0','ON','INPUT'))
for c in ('0','-20'):
    for x,t in ((0,'links'),(1.,'rechts')): mess(f'RETURN 2 – RETURN 3, COARSE {de(c)} dB, WET, FINE {t}',R_('2'),R_('3'),stell('0 dB',c,'ON','RETURN'),x)
ALT=list(TA)
for r in ('R9','R14','R15','R16','R17'): mess(f'direkt an {r}',('N',P[r]['1']),('N',P[r]['2']),G0)
mess('RETURN 2 – RETURN 3, COARSE −20 dB, WET, FINE Mitte',R_('2'),R_('3'),stell('0 dB','-20','ON','RETURN'),.5)
for j in J:
    for p in '123': mess(f'{j} {p} – Lötpunkt {p} an der Platine',(j,p),('N',J[j][p]),G0)
for j in ('SEND','OUTPUT'):
    for a,b in ('12','13','23'): mess(f'{j} {a} – {j} {b}',(j,a),(j,b),G0)
for p in '23':
    mess(f'INPUT {p} – R{16+int(p)-2} Schalterseite, SEND ON',I_(p),('N',P['SW3']['25'[int(p)-2]]),G0); mess(f'SEND 1 – R{16+int(p)-2} Schalterseite, SEND OFF',S_('1'),('N',P['SW3']['25'[int(p)-2]]),stell('0 dB','0','OFF','INPUT'))
def ohm(m,v=None,skip=(),plus=(),dreh=None,weg=()):
    a,b,st,x=TA[m]; k=lambda t:(dreh or {}).get(t,t)
    def kn(t): z=k(t); return t[1] if t[0]=='N' else ('frei'+t[0]+t[1]) if t in weg else J[z[0]][z[1]]
    A_,B_=kn(a),kn(b)
    if A_==B_: return .05
    pt=[z for z in parts(st,x,v,skip) if z[1]=='R']+list(plus)+[('n'+n,'R',n,'GND',1e8) for n in {A_,B_}-{'GND'}]
    V=solve(pt,[(A_,B_,1.,1.)],1e-6); d=np.real(V(A_)-V(B_)); return min(5e6,d/max(1e-9,1-d))
def fehlerliste():
    F=[]
    for r in VAL: F+=[(f'{r} offen',dict(skip=(r,))),(f'{r} kurzgeschlossen',dict(plus=(('X','R',P[r]['1'],P[r]['2'],.05),)))]
    W=sorted({v for v in VAL.values()})
    for r in VAL: F+=[(f'{r} mit {w:g} Ω statt {VAL[r]:g} Ω',dict(v={r:float(w)})) for w in W if w!=VAL[r]]
    F+=[('Poti linear statt logarithmisch',dict(v={'MITTE':.5})),('Poti 1 kΩ',dict(v={'RV':1e3})),('Poti 100 kΩ',dict(v={'RV':1e5}))]
    for j in J:
        for a,b in (('1','2'),('1','3'),('2','3')):
            F+=[(f'{j}: Kabel {a} und {b} vertauscht',dict(dreh={(j,a):(j,b),(j,b):(j,a)})),(f'{j}: Kurzschluss {a}–{b}',dict(plus=(('X','R',J[j][a],J[j][b],.05),)))]
        F+=[(f'{j}: Kabel {a} fehlt',dict(weg=((j,a),))) for a in '123']
    for a,b in itertools.combinations(J,2): F.append((f'{a} und {b} verwechselt',dict(dreh={**{(a,k):(b,k) for k in '123'},**{(b,k):(a,k) for k in '123'}})))
    for s in SW:
        for p,(a,b) in enumerate((('1','3'),('4','6'))): F.append((f'{s}: Kontakt {"ab"[p]} macht keinen Kontakt',dict(skip=(s+'ab'[p],))))
    F.append(('Lötbrücke JP1 geschlossen',dict(plus=(('X','R','GND','LOOP_GND',.05),))))
    return F
if __name__=='__main__':
    say('# Testbericht Szenarien\n\nAlle Werte sind gerechnet, nicht gemessen. Zusätzlich zum [Grundtest](ergebnis_schaltung.md) enthalten: 10 m Kabel, 1 nF je Schutzdiode, 2 pF je offenem Schaltkontakt und zwischen RETURN und OUTPUT (angenommen).\n')
    EX=ProcessPoolExecutor(min(8,os.cpu_count() or 2))
    # 1. alles mit allem
    A_=[(st,x,i,r,o,s) for st in STATES for x in (0,.5,1.) for i in QI for r in QR for o in ZO for s in ZS]
    E=list(EX.map(fall,A_,chunksize=100)); ZAHL['Geräte und Stellungen']=len(E)
    say(f'## Alle Geräte in allen Stellungen\n\n16 Schalterstellungen × 3 Stellungen von FINE × {len(QI)} Quellen an INPUT × {len(QR)} an RETURN × {len(ZO)} Ziele an OUTPUT × {len(ZS)} an SEND = **{len(E)} Kombinationen**, jede bei 20 Hz bis 20 kHz.\n\n| Prüfung | Ergebnis | |\n|---|---|---|')
    V_=[z for z in E if not erlaubt(z[0])]; E=[z for z in E if erlaubt(z[0])]; dry=[z for z in E if z[0][0]['SW1']=='INPUT']; wet=[z for z in E if z[0][0]['SW1']=='RETURN']
    info('Aufbauten laut Anleitung',f'{len(E)} erlaubt, {len(V_)} verboten (OUTPUT an unsymmetrischem Gerät, oder Pedal bei COARSE 0 dB, Cinch dort nur am Line-Eingang mit FINE rechts). Die nächsten Zeilen gelten für die erlaubten')
    sp=lambda L:de(f'{max(L):.1f} bis {min(L):.1f} dB'); t1=lambda a:f'{a[2]}, OUTPUT an {a[4]}, SEND an {a[5]}'
    laut=lambda L,k:min(L,key=lambda z:z[1][k][2])[0]
    D0=[z for z in dry if z[0][0]['SW5']=='0 dB']; L=[e[0][2] for a,e in D0]; check('DRY, INPUT 0 dB',min(L)>-13,sp(L)+f'. Am leisesten: {t1(laut(D0,0))}')
    D3=[z for z in dry if z[0][0]['SW5']!='0 dB']; L=[e[0][2] for a,e in D3]; check('DRY, INPUT −34 dB',max(L)<-31 and min(L)>-44,sp(L))
    for c,lo in (('0',-13),('-20',-33)):
        w=[z for z in wet if z[0][0]['SW4']==c and z[0][1]==1]; L=[e[1][2] for a,e in w]; a=laut(w,1); check(f'WET, COARSE {de(c)} dB, FINE rechts',min(L)>lo,sp(L)+f'. Am leisesten: {a[3]}, OUTPUT an {a[4]}')
    L=[e[1][2] for a,e in wet if a[1]==0]; check('WET, FINE links',max(L)<-34,de(f'überall leiser als {max(L):.1f} dB'))
    gang=lambda L,k:max(((max(e[k])-min(e[k])),i) for i,(a,e) in enumerate(L))
    x,i=gang(dry,0); check('Klang DRY, 20 Hz bis 20 kHz',x<1.5,de(f'höchstens {x:.2f} dB Unterschied. Schlimmster Fall: ')+t1(dry[i][0]))
    for n,q_,lim in (('Klang WET, OUTPUT an Mikrofoneingang',[z for z in wet if z[0][1]>0 and 'Mikrofon' in z[0][4]],1.5),('Klang WET, OUTPUT an Line-Eingang, COARSE 0 dB',[z for z in wet if z[0][1]>0 and 'Mikrofon' not in z[0][4] and z[0][0]['SW4']=='0'],1.5),('Klang WET, OUTPUT an Line-Eingang, COARSE −20 dB',[z for z in wet if z[0][1]>0 and 'Mikrofon' not in z[0][4] and z[0][0]['SW4']!='0'],3)):
        x,i=gang(q_,1); a,e=q_[i]; check(n,x<lim,de(f'höchstens {x:.2f} dB, am stärksten bei {FQ[e[1].index(min(e[1]))]} Hz. Schlimmster Fall: ')+f'{a[3]}, {a[4]}')
    falsch=lambda a:a[0]['SW5']=='0 dB' and a[0]['SW3']=='ON' and 'Mikrofon' not in a[2] and 'Mikrofon' in a[5]   # Line-Pegel bei 0 dB auf einen Mikrofoneingang, laut Aufdruck gehoert dafuer -34 dB
    for n,L,k in (('Übersprechen RETURN in DRY',dry,1),('Übersprechen INPUT in WET',[z for z in wet if not falsch(z[0])],0)):
        a,e=max(L,key=lambda z:z[1][k][2]); check(n,e[k][2]<-40 and max(z[1][k][3] for z in L)<-40,de(f'höchstens {e[k][2]:.0f} dB bei 1 kHz, {max(z[1][k][3] for z in L):.0f} dB bei 10 kHz. Schlimmster Fall: ')+f'{a[2]} an INPUT, {a[3]} an RETURN')
    info('Bedienfehler: Line-Quelle bei INPUT 0 dB an SEND mit Mikrofoneingang',de(f'INPUT ist in WET mit bis zu {max(e[0][2] for a,e in wet if falsch(a)):.0f} dB zu hören, aber nur mit Cinch oder Pedal an RETURN. Richtig ist −34 dB'))
    U=[z for z in V_ if ZO[z[0][4]][1]=='offen']; M_=[z for z in V_ if ZO[z[0][4]][1]=='mono']; mx=lambda L,k,c:max(e[k][2] for a,e in L if c(a))
    for n,L in (('OUTPUT an unsymmetrischem Gerät, Ring offen',U),('OUTPUT mit Mono-Kabel',M_)):
        x=max(max(e[0])-min(e[0]) for a,e in L if a[0]['SW1']=='INPUT'); info('Verboten: '+n,de(f"INPUT −34 dB senkt teils nur um {-mx(L,0,lambda a:a[0]['SW1']=='INPUT' and a[0]['SW5']!='0 dB'):.0f} dB, FINE ganz links nur um {-mx(L,1,lambda a:a[0]['SW1']=='RETURN' and a[1]==0):.0f} dB, Klang ändert sich um bis zu {x:.1f} dB, INPUT ist in WET mit bis zu {mx(L,0,lambda a:a[0]['SW1']=='RETURN'):.0f} dB zu hören"))
    # 2. Gegenprobe
    jobs=[(st,x,fr) for st in STATES for x in (0,.5,1.) for fr in ('INPUT','RETURN')]
    with ThreadPoolExecutor(6) as ex: D=list(ex.map(spice_ac,jobs))
    ZAHL['Gegenproben']=len(D)*5; check('Zweites Rechenprogramm',max(D)<.05,de(f'{len(D)*5} Pegel mit ngspice nachgerechnet, größte Abweichung {max(D):.3f} dB'))
    # 3. echte Aufbauten
    say('\n## Echte Aufbauten\n\nEmpfohlene Schalterstellungen. Gesucht ist die Stellung von FINE, bei der WET so laut ist wie DRY. „pro 2°“ sagt, wie fein sich dort einstellen lässt.\n\n| Aufbau | INPUT | COARSE | DRY am OUTPUT | FINE für gleiche Lautstärke | pro 2° | |\n|---|---|---|---|---|---|---|')
    RIG=[('Mikrofon → Mischpult, Interface als Bearbeitung','Mikrofon 150 Ω',.005,'Interface symmetrisch 100 Ω',1.23,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','-20'),
         ('dasselbe, Interface-Ausgang auf 0,3 V heruntergedreht','Mikrofon 150 Ω',.005,'Interface symmetrisch 100 Ω',.3,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','-20'),
         ('Leises Mikrofon (1 mV), Interface auf −10 dBV','Mikrofon 150 Ω',.001,'Interface symmetrisch 100 Ω',.316,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','-20'),
         ('dasselbe, Interface-Ausgang auf 0,1 V heruntergedreht','Mikrofon 150 Ω',.001,'Interface symmetrisch 100 Ω',.1,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','-20'),
         ('Lautes Mikrofon (50 mV), Interface','Mikrofon 150 Ω',.05,'Interface symmetrisch 100 Ω',1.23,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','-20'),
         ('Mikrofon, Interface, Pedal direkt an RETURN','Mikrofon 150 Ω',.005,'Pedal 1 kΩ',.3,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','-20'),
         ('Mikrofon, schwaches Pedal (10 kΩ, 0,1 V)','Mikrofon 150 Ω',.005,'Pedal 10 kΩ',.1,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','-20'),
         ('Mikrofon, Bearbeitung mit Mikrofonpegel','Mikrofon 150 Ω',.005,'Interface symmetrisch 100 Ω',.01,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','0 dB','0'),
         ('Studiogerät (Line) → Mikrofoneingang','Line symmetrisch 100 Ω',1.23,'Interface symmetrisch 100 Ω',1.23,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','-34 dB','-20'),
         ('Keyboard → Mikrofoneingang, SEND über Interface zum Pedal','Keyboard Mono-Klinke 1 kΩ',.316,'Pedal 1 kΩ',.3,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','-34 dB','-20'),
         ('Handy → Mikrofoneingang','Handy 30 Ω',.316,'Interface symmetrisch 100 Ω',1.23,'Mikrofoneingang 3 kΩ','Mikrofoneingang 1,5 kΩ','-34 dB','-20'),
         ('Studiogerät → Line-Eingang, Bearbeitung etwas lauter (+3 dB)','Line symmetrisch 100 Ω',1.23,'Interface symmetrisch 100 Ω',1.74,'Line 20 kΩ','Line 20 kΩ','0 dB','0'),
         ('Studiogerät → Line-Eingang, Bearbeitung gleich laut','Line symmetrisch 100 Ω',1.23,'Interface symmetrisch 100 Ω',1.23,'Line 20 kΩ','Line 20 kΩ','0 dB','0'),
         ('Cinch-Gerät als Bearbeitung → Line-Eingang','Line symmetrisch 100 Ω',1.23,'Cinch 1 kΩ',1.7,'Line 20 kΩ','Line 20 kΩ','0 dB','0'),
         ('Röhrengerät als Bearbeitung → Line-Eingang','Line symmetrisch 100 Ω',1.23,'Röhrengerät 600 Ω',2.5,'Line 20 kΩ','Line 20 kΩ','0 dB','0')]
    for n,i,vi,r,vr,o,s,p5,p4 in RIG:
        def pegel(src,x=1.):
            st=stell(p5,p4,'ON',src); V=solve(parts(st,x)+rest(st),ein('INPUT',vi*(src=='INPUT'),*QI[i])+ein('RETURN',vr*(src=='RETURN'),*QR[r]),1000,aus('OUTPUT',*ZO[o])+aus('SEND',*ZS[s])); return abs(V(J['OUTPUT']['2'])-V(J['OUTPUT']['3']))
        ziel=pegel('INPUT'); L=[db(pegel('RETURN',k/150)/ziel) for k in range(151)]; k=min(range(151),key=lambda k:abs(L[k])); st=max(abs(L[min(150,k+1)]-L[k]),abs(L[k]-L[max(0,k-1)])); ZAHL['Aufbauten']+=1
        ok=abs(L[k])<=max(2,st) ; t='ganz rechts, WET bleibt %.1f dB leiser'%-L[k] if k==150 and L[k]<-.3 else '%d %% des Wegs'%(k/1.5)
        say(f'| {n} | {de(p5)} | {de(p4)} dB | '+de(f'{ziel*1000:.0f} mV' if ziel>.01 else f'{ziel*1000:.1f} mV')+f' | {de(t)} | '+de(f'{st:.1f} dB')+f" | {'**FEHLER**' if not ok else 'grob, Quelle an RETURN leiser stellen' if st>1 else 'ok'} |"); ok or bad.append('Aufbau: '+n)
    def sendpegel(p5,o,i,v): st=stell(p5,'-20','ON',o); V=solve(parts(st,1.)+rest(st),ein('INPUT',v,*QI[i])+ein('RETURN',0,*QR['Pedal 1 kΩ']),1000,aus('OUTPUT',3000)+aus('SEND',*ZS['Pedal, Ring offen'])); return abs(V(J['SEND']['2'])-V(J['SEND']['1']))*1e3
    w={(p5,i):[sendpegel(p5,o,i,v) for o in ('INPUT','RETURN')] for p5 in ('0 dB','-34 dB') for i,v in (('Line symmetrisch 100 Ω',1.23),('Keyboard Mono-Klinke 1 kΩ',.316))}
    say('\n**Pedal direkt an SEND**, Spannung am Pedal, während die Box auf DRY / WET steht: '+de('; '.join(f'{i}, INPUT {p5}: {a:.0f} / {b:.0f} mV' for (p5,i),(a,b) in w.items()))+'. Pedale brauchen etwa 100 bis 1000 mV, deshalb direkt nur bei INPUT 0 dB.')
    min(min(x) for (p5,i),x in w.items() if p5=='0 dB')>100 or bad.append('Pedal an SEND bei INPUT 0 dB zu leise')
    # 4. Brummen je Kabelart
    say('\n## Brummen je nach Kabel\n\nJe 1 mV Störung zwischen den Massen, alle Bauteile mit zufälliger Abweichung, 95 % der Fälle liegen darunter. OUTPUT an einem Mikrofoneingang.\n\n| SEND | RETURN | DRY | WET, COARSE −20 dB | WET, COARSE 0 dB |\n|---|---|---|---|---|')
    rng=np.random.default_rng(3); NOM={**VAL,**CAP,'RV':POT}; Z=[{k:NOM[k]*(1+rng.uniform(-t,t)) for k,t in TOL.items()} for _ in range(60)]
    def brumm(st,x,r,s,i=(150,'sym')):
        h=[]
        for v in Z: V=solve(parts(st,x,v),ein('INPUT',0,*i)+ein('RETURN',0,*r)+[('LOOP_GND','GND',.001,.1)],50,aus('OUTPUT',3000)+aus('SEND',*s)); h.append(abs(V(J['OUTPUT']['2'])-V(J['OUTPUT']['3']))*1e6)
        ZAHL['Brummfälle']+=len(h); return float(np.percentile(h,95))
    TAB={}
    for sn,s in (('Stereokabel',(1500,'sym')),('Pedal, Ring offen',(500000,'offen')),('Mono-Kabel (nicht erlaubt)',(500000,'mono'))):
        for rn,r in (('symmetrisch',(100,'sym')),('Pedal, Mono-Kabel',(1000,'mono'))):
            t=[brumm(stell('0 dB','0','ON','INPUT'),1.,r,s)]+[max(brumm(stell('0 dB',c,'ON','RETURN'),x,r,s) for x in (0,.1,.3,.6,1.)) for c in ('-20','0')]; TAB[sn[:4],rn[:4]]=t; say(f'| {sn} | {rn} | '+' | '.join(de(f'{x:.1f} µV') for x in t)+' |')
    kb=brumm(stell('0 dB','0','ON','INPUT'),1.,(100,'sym'),(20000,'sym'),(1000,'mono')); k3=brumm(stell('-34 dB','0','ON','INPUT'),1.,(100,'sym'),(20000,'sym'),(1000,'mono'))
    say('\n| Prüfung | Ergebnis | |\n|---|---|---|')
    check('DRY mit unsymmetrischer Quelle (Keyboard, 0,3 V)',kb<120 and k3<2,de(f'INPUT 0 dB: {kb:.0f} µV, das sind {-db(kb*1e-6/.316):.0f} dB unter dem Ton. INPUT −34 dB: {k3:.1f} µV'))
    check('DRY mit symmetrischer Quelle brummt mit erlaubten Kabeln nicht',max(TAB[k][0] for k in TAB if k[0]!='Mono')<1,de('höchstens %.1f µV'%max(TAB[k][0] for k in TAB if k[0]!='Mono')))
    check('WET mit COARSE −20 dB brummt kaum, auch mit Pedal',max(TAB[k][1] for k in TAB if k[0]!='Mono')<12,de('höchstens %.1f µV'%max(TAB[k][1] for k in TAB if k[0]!='Mono')))
    # 5. Umschalten: Hebel in der Mitte, alle Kontakte offen
    m=0
    for st in STATES:
        for s in SW:
            pt=[z for z in parts(st,.5,skip=(s+'a',s+'b')) if z[1]=='R']; V=solve(pt,[(n,'GND',.001,1e6) for n in (P['SW1']['2'],P['SW1']['5'],P['SW3']['1'],P['SW3']['4'])],1e-6); m=max(m,*(abs(V(n)) for n in (P['SW1']['2'],P['SW1']['5'],P['SW3']['1'],P['SW3']['4']))); ZAHL['Umschaltmomente']+=1
    check('Beim Umschalten hängt keine Leitung in der Luft',m<.0002,'OUTPUT und INPUT-Zweig werden auch mitten im Umschalten von 22 kΩ auf Masse gehalten')
    # 6. Rauschen
    k4=4*1.38e-23*300*20000; rau=0
    for st in STATES:
        for x in np.linspace(0,1,21):
            V=solve(parts(st,x),[(J['OUTPUT']['2'],J['OUTPUT']['3'],1.,1e6)]+ein('INPUT',0,150)+ein('RETURN',0,100),1000,aus('OUTPUT',3000)+aus('SEND',1500)); d=V(J['OUTPUT']['2'])-V(J['OUTPUT']['3']); z=np.real(d/(1-d)*1e6); rau=max(rau,(k4*z)**.5)
    check('Eigenrauschen',rau<1e-6,de(f'höchstens {rau*1e6:.2f} µV, bei 5 mV Mikrofonsignal {db(.005/rau):.0f} dB darunter'))
    # 7. Aufbaufehler
    F=fehlerliste(); ZAHL['Aufbaufehler']=len(F); soll={m:ohm(m) for m in TA}; rng=np.random.default_rng(5); g={m:[] for m in TA}
    for _ in range(60):
        v={k:NOM[k]*(1+rng.uniform(-t,t)) for k,t in TOL.items()}; v['REST']=rng.uniform(.5,10); v['MITTE']=rng.uniform(.1,.2)
        for m in TA: g[m].append(ohm(m,v))
    lo={m:min(g[m])*.985-.5 for m in TA}; hi={m:max(g[m])*1.015+.5 for m in TA}      # dazu 1,5 % fuer das Multimeter
    K={n:{m for m in TA if not lo[m]<=ohm(m,**f)<=hi[m]} for n,f in F}; offen=set(n for n in K if K[n]); wahl=[]
    while offen: b=max(TA,key=lambda m:(sum(m in K[n] for n in offen),-list(TA).index(m))); wahl.append(b); offen-={n for n in offen if b in K[n]}
    rest_=[n for n in K if not K[n]]; fo=lambda x:'offen' if x>1e6 else de(f'{x/1000:.1f} kΩ' if x>=1000 else f'{x:.0f} Ω'); aussen=sum(1 for n in K if K[n]&set(ALT))
    say(f'\n## Findet das Multimeter Aufbaufehler?\n\n{len(F)} einzelne Fehler: jeder Widerstand offen, kurzgeschlossen oder mit falschem Wert, Kabel vertauscht, vergessen oder kurzgeschlossen, Buchsen verwechselt, Schaltkontakte ohne Kontakt. Nur an den Buchsen gemessen fallen {aussen} davon auf, mit den Messungen an der Platine **{len(F)-len(rest_)}**.\n\n| Messung | Soll | erlaubt |\n|---|---|---|')
    for m in sorted(wahl,key=list(TA).index): say(f'| {m} | {fo(soll[m])} | '+('kein Durchgang' if soll[m]>1e6 else 'unter 2 Ω' if soll[m]<1 else f'{fo(max(0,lo[m]))} bis {fo(hi[m])}')+' |')
    say('\nSEND und OUTPUT zeigen kurz Durchgang, bis die Elkos geladen sind. '+('Nicht gefunden: '+', '.join(rest_)+'.' if rest_ else 'Alle Fehler der Liste werden gefunden.')+' Elkos, C1 und Dioden prüft das nicht.')
    (len(F)-len(rest_))/len(F)>.97 or bad.append('Multimeter findet zu wenige Fehler')
    say('\n## Ergebnis\n\nGerechnet: '+', '.join(f'{v} {k}' for k,v in ZAHL.items())+'.\n\n'+('Alle Prüfungen bestanden.' if not bad else 'Auffällig:\n\n'+'\n'.join('- '+b for b in bad)))
    open(sys.argv[2],'w').write('\n'.join(out)+'\n'); print('\n'.join(out)); sys.exit(bool(bad))
