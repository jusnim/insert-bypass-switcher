"""Sollwerte fuer die Gehaeusetests. Jede Zahl steht nur an einer Stelle: Lochmasse und Aussenmass in der Doku, Schrauben in der Bestellanleitung,
Bauteile in ende_zu_ende_daten.json (Hersteller), Toleranzen und Grenzen in sollwerte.json."""
import os,re,json
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H)); GEH=R+'/2_Quelldateien/Gehaeuse/'; BEST=R+'/1_Bestellung/JLCCNC/'
def rd(f): return open(R+'/'+f,encoding='utf8').read()
zahl=lambda t:float(t.replace('−','-').replace(',','.'))
HERST=json.load(open(H+'/ende_zu_ende_daten.json')); SOLL=json.load(open(H+'/sollwerte.json')); FERT,MONT,GRENZ,SCHR=(SOLL[k] for k in ('fertigung','montage','grenzen','schrauben'))
TEIL=lambda art:next(t for t in HERST['teile'].values() if t['art']==art)
DOKU=rd('3_Dokumentation/4_Gehaeuse.md'); KAUF=rd('1_Bestellung/README.md'); LIES=rd('3_Dokumentation/7_Nachbauen.md')
AUSSEN=dict(zip('BHT',map(zahl,re.search(r'Gehäuse ist ([\d,]+) × ([\d,]+) × ([\d,]+) mm',DOKU).groups()))); BLECH=zahl(re.search(r'Aluminiumblech, ([\d,]+) mm dick',DOKU)[1]); SPALT=zahl(re.search(r'sind rundum ([\d,]+) mm Luft',DOKU)[1])
def bohrungen():
    """Lochtabellen der Doku -> Liste (Seite, Name, von links, von oben oder von der Front, Durchmesser), alles von aussen gesehen"""
    L=[]
    for teil in ('### Front','### Oben und unten','### Rückseite'):
        a=DOKU.index(teil); b=DOKU.find('\n#',a+5); T=[[c.strip() for c in z.strip('| ').split('|')] for z in DOKU[a:b].splitlines() if z.startswith('|')]; ds=re.search(r'Ø ([\d,]+)',T[0][-1])
        for z in T[2:]:
            seite='Vorne' if 'Front' in teil else 'Hinten' if 'Rück' in teil else 'Oben' if 'oben' in z[0] else 'Unten'
            for x in z[1].split(' und '):
                L.append((seite,z[0],zahl(x),zahl(z[2]),zahl(z[3]))); m=len(z)>4 and re.search(r'Abstand (\d+(?:,\d+)?) × (\d+(?:,\d+)?)',z[4])
                if m:   # Lage der diagonalen Schraubloecher vom Hersteller, Abstand aus der Doku
                    for a_,b_ in HERST['buchsen']['KOMBI' if seite=='Oben' else 'XLR']['schrauben']: L.append((seite,'Schraube '+z[0],zahl(x)+zahl(m[1])/2*(1 if a_>0 else -1),zahl(z[2])+zahl(m[2])/2*(1 if b_>0 else -1),zahl(ds[1])))
    return L
BOHR=bohrungen(); LOCH=lambda name:[l for l in BOHR if name in l[1] and not l[1].startswith('Schraube ')]
def kauf(teil,gewinde):
    """Anzahl und Schraubenlaenge laut Bestellanleitung"""
    m=re.search(r'\| ([\d+ ]+) \| '+teil+r' \| [^|]*?'+gewinde+r' × ([\d,]+) mm',KAUF); return sum(int(n) for n in m[1].split('+')[:1]),zahl(m[2])
# ---- Schaltung: Werte aus der Platine und den Herstellerdaten, Pegel aus der Doku
SCHALT,JLC=SOLL['schaltung'],SOLL['jlcpcb']; POTI=TEIL('POTI'); KURVE={int(k)/100:tuple(map(tuple,v)) for k,v in sorted(SOLL['poti_kennlinien'].items(),key=lambda x:int(x[0]))}
def ohmwert(s): s=s.split()[0]; return float(re.sub('[kR]','.',s).rstrip('.'))*(1e3 if 'k' in s else 1)   # 4k7 -> 4700
def farad(s): m=re.match(r'(\d+)([nu])',s); return int(m[1])*{'n':1e-9,'u':1e-6}[m[2]]
def widerstaende(wert): return {r:ohmwert(w) for r,w in sorted(wert.items(),key=lambda x:(x[0][0],int(re.sub(r'\D','',x[0]) or 0))) if re.fullmatch(r'R\d+',r)}
def kondensatoren(wert): return {c:farad(w) for c,w in sorted(wert.items()) if re.fullmatch(r'C\d+',c)}
def bestellt():
    """Referenz -> Herstellerdaten des bestellten Teils"""
    import csv; return {r:HERST['teile'][z['JLCPCB Part #']] for n in PLATINEN for z in csv.DictReader(open(R+f'/1_Bestellung/JLCPCB/{n}/stueckliste_bom_v23.csv')) for r in z['Designator'].split(',') if r[0]!='J'}
PLATINEN=('Schalterplatine','Buchsenplatine'); BUCHSE={'INPUT':('J3','J3'),'RETURN':('J4','J4'),'SEND':('J5','J7'),'OUTPUT':('J6','J8')}   # Name -> Teil mit XLR-Kontakten, Teil mit Klinkenkontakten
def platinen(ordner):
    """beide Platinen als ein Netz: {Teil: {Stift: Netz}}, {Teil: Wert}, dazu je Buchse {1,2,3}. Die Folienkabel verbinden, was sich geometrisch gegenueberliegt."""
    import pcbnew as p; mm=p.ToMM; P={}; W={}; K={}; eigen={}
    for n in PLATINEN:
        b=p.LoadBoard(f'{ordner}/{n.lower()}_v23.kicad_pcb'); mitte=mm(b.GetBoardEdgesBoundingBox().GetCenter().x)
        for f in b.GetFootprints():
            r=f.GetReference()
            if r in ('J1','J2'):   # Lage der Adern in der Box, von vorn gesehen. Die Buchsenplatine zeigt nach hinten, ihre x-Achse ist gespiegelt
                for q in f.Pads():
                    if q.GetNumber()!='MP': K.setdefault((r,round((mm(q.GetPosition().x)-mitte)*(1 if n[0]=='S' else -1),2)),{})[n]=q.GetNetname()
                continue
            assert r not in P,f'{r} gibt es auf beiden Platinen'; W[r]=f.GetValue(); P[r]={}
            for q in f.Pads():
                if q.GetNumber(): P[r][q.GetNumber()]=q.GetNetname(); eigen.setdefault(q.GetNetname(),set()).add(n)
    assert len(K)==32 and all(len(v)==2 for v in K.values()),'Folienkabel: Adern liegen sich nicht gegenueber'
    verbunden=set()
    for k,v in K.items():
        a,b=(v[n] for n in PLATINEN); assert a==b or not a,f'Folienkabel {k} verbindet {a} mit {b}'; verbunden|={a}
    fehlt={n for n,o in eigen.items() if n and len(o)==2}-verbunden; assert not fehlt,f'keine Ader fuer {fehlt}'
    for n,(x,k) in BUCHSE.items():
        P[n]={z:P[x][z] for z in '123'}; assert [P[k][z] for z in 'STR']==[P[n][z] for z in '123'],f'{n}: Klinke und XLR verschieden'
    return P,W
def regelweg():
    """Pegeldoku: COARSE -> ((FINE in %, Pegel in dB), ...)"""
    T=[[c.strip() for c in z.strip('| ').split('|')] for z in rd('3_Dokumentation/8_Pegel.md').splitlines() if z.startswith('|')]; i=next(i for i,z in enumerate(T) if z[0]=='COARSE 0 dB' and len(z)==8)
    x=[zahl(re.search(r'\d+',c)[0]) for c in T[i-2][1:]]; return {z[0].split()[1].replace('−','-'):tuple(zip(x,map(zahl,z[1:]))) for z in T[i:i+2]}
def modell(pj,*opt):
    """fuehrt gehaeuse_modell.py bis vor die Pruefungen aus und gibt alle Namen zurueck (braucht cadquery)"""
    import sys,tempfile; q=open(GEH+'gehaeuse_modell.py').read(); alt=sys.argv; sys.argv=['x',pj,tempfile.mkdtemp(),*opt]; g={'__name__':'m'}
    try: exec(q[:q.index('# ---------------------------------------------------------------- PRUEFUNG')],g)
    finally: sys.argv=alt
    return g
class Pruefer:
    n=0
    def __call__(s,ok,t,x=''): s.n+=not ok; print(('ok     ' if ok else 'FEHLER ')+t,x,flush=True); return ok
    def ende(s,gut='0 FEHLER'): import sys; print('ERGEBNIS:',gut if not s.n else f'{s.n} FEHLER'); sys.exit(bool(s.n))
