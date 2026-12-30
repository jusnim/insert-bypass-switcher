"""Vergleicht Gerber-ZIP, Stueckliste und Bestueckung mit der Platine: python3 bestelldaten_testen.py platine.kicad_pcb bestellordner"""
import sys,math,zipfile,csv,glob,re,os,subprocess,tempfile,pcbnew as p
b=p.LoadBoard(sys.argv[1]); d=sys.argv[2]; mm=p.ToMM; bad=0
def ck(t,ok,x=''): global bad; bad+=not ok; print('ok    ' if ok else 'FEHLER',t,x)
g=lambda e:(lambda l:l[0] if len(l)==1 else sys.exit(f'FEHLER {e}: {len(l)} Dateien'))(glob.glob(d+'/'+e)); z=zipfile.ZipFile(g('gerber*.zip')); n=z.namelist()
ck('Gerber vollstaendig',all(any(x.endswith(e) for x in n) for e in('F_Cu.gtl','B_Cu.gbl','F_Mask.gts','B_Mask.gbs','F_Paste.gtp','F_Silkscreen.gto','B_Silkscreen.gbo','Edge_Cuts.gm1','-PTH.drl','-NPTH.drl')),f'{len(n)} Dateien')
def drl(e):
    s=z.read([x for x in n if x.endswith(e)][0]).decode(); t={}; o=[]; c=None
    for l in s.splitlines():
        if m:=re.match(r'T(\d+)C([\d.]+)',l): t[m[1]]=float(m[2])
        elif m:=re.match(r'T(\d+)$',l): c=m[1]
        elif m:=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)(?:G85X(-?[\d.]+)Y(-?[\d.]+))?',l):
            x,y=float(m[1]),float(m[2]); 
            if m[3]: x,y=(x+float(m[3]))/2,(y+float(m[4]))/2
            o.append((round(x,2),round(-y,2),round(t[c],2)))
    return sorted(o)
pth,npth=[],[]
for f in b.GetFootprints():
    for q in f.Pads():
        if q.GetDrillSize().x: (npth if q.GetAttribute()==p.PAD_ATTRIB_NPTH else pth).append((round(mm(q.GetPosition().x),2),round(mm(q.GetPosition().y),2),round(min(mm(q.GetDrillSize().x),mm(q.GetDrillSize().y)),2)))
for v in b.GetTracks():
    if v.GetClass()=='PCB_VIA': pth.append((round(mm(v.GetPosition().x),2),round(mm(v.GetPosition().y),2),round(mm(v.GetDrill()),2)))
same=lambda a,c:len(a)==len(c) and all(max(abs(u-w) for u,w in zip(x,y))<.02 for x,y in zip(sorted(a),sorted(c)))
A=drl('-PTH.drl'); 
slots=sum(1 for q in pth if q[2]==1.2); ck('Bohrungen',same([q for q in A if q[2]!=1.2],[q for q in pth if q[2]!=1.2]) and same(drl('-NPTH.drl'),npth),f'{len(pth)} metallisiert (davon {slots} Langloecher), {len(npth)} ohne Metall')
bom={x:r for r in csv.DictReader(open(g('stueck*.csv'))) for x in r['Designator'].split(',')}; cpl={r['Designator']:r for r in csv.DictReader(open(g('best*cpl*.csv')))}; F={f.GetReference():f for f in b.GetFootprints()}
ck('Stueckliste = Bestueckung',set(bom)==set(cpl),f'{len(bom)} Bauteile')
smd={r for r,f in F.items() if any(q.GetAttribute()==p.PAD_ATTRIB_SMD for q in f.Pads()) and r!='JP1'}; SWI={'SW1','SW3','SW4','SW5'}; POT={'RV1'}
ck('alle SMD-Teile, Schalter und Poti enthalten',smd|SWI|POT==set(bom))
# Hinter jeder Bestellnummer muss laut Herstellerdaten das Teil stehen, das die Platine verlangt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from gemeinsam import HERST,JLC,ohmwert,farad
TEILE={r:HERST['teile'].get(x['JLCPCB Part #']) for r,x in bom.items()}
def passt(r):
    t,w=TEILE[r],F[r].GetValue()
    return bool(t) and (t['art']=='R' and abs(t['wert']-ohmwert(w))<1e-6 if re.fullmatch(r'R\d+',r) else t['art'] in('C','ELKO') and abs(t['wert']/farad(w)-1)<1e-6 if r[0]=='C' else t['typ'] in w or w in t['typ'] or t['typ'].split('-A103')[0] in w)
fx=[r for r in bom if not passt(r)]; ck('JLCPCB-Nummern: Wert und Typ wie auf der Platine',not fx,f'{len(bom)} Teile'+(f', falsch: {fx}' if fx else ''))
# Lochbild ATE2D: 2,54 x 2,54, Reihe 1-2-3 neben 4-5-6
R=lambda r,k:(lambda q:(round(mm(q.x),2),round(mm(q.y),2)))(F[r].FindPadByNumber(k).GetPosition()); ab=lambda r,k,l:round(sum((u-w)**2 for u,w in zip(R(r,k),R(r,l)))**.5,2)
ck('Schalter: Raster 2,54 mm, Löcher 1,0 mm',all('ATE2D-2M3-10-Z' in bom[r]['Comment'] and [ab(r,*k) for k in('12','23','45','56','14','25','36')]==[2.54]*7 and all(abs(mm(q.GetDrillSize().x)-1)<.001 for q in F[r].Pads()) for r in SWI))
q=F['RV1'].GetPosition(); q=(mm(q.x),mm(q.y)); L_=sorted((round(mm(t.GetPosition().x)-q[0],2),round(mm(t.GetPosition().y)-q[1],2),round(mm(t.GetDrillSize().x),2),round(mm(t.GetDrillSize().y),2)) for t in F['RV1'].Pads() if t.GetNumber()=='MP')
ck('Poti: Lochbild R09542N0, Laschen 9,5 und Stifte 2,5 mm auseinander, 7,5 mm unter der Achse','R09542N0' in bom['RV1']['Comment'] and [tuple(round(u-w,2) for u,w in zip(R('RV1',k),q)) for k in '123']==[(-2.5,7.5),(0,7.5),(2.5,7.5)] and [x[:2] for x in L_]==[(-4.75,0),(4.75,0)] and all(2.4<=x[2]<=2.6 and 1.2<=x[3]<=1.3 for x in L_))
T=[f for r,f in F.items() if r in('D5','D6','D7','D8')]; ck('Schutzdioden: Lötflächen 1,2 x 1,2, Mitten 3,2 mm auseinander',all(ab(f.GetReference(),'1','2')==3.2 and all(abs(mm(q.GetSize().x)-1.2)+abs(mm(q.GetSize().y)-1.2)<.001 for q in f.Pads()) for f in T))
# Fertigungsgrenzen von JLCPCB, mit Abstand
ring=min([min(mm(q.GetSize().x-q.GetDrillSize().x),mm(q.GetSize().y-q.GetDrillSize().y))/2 for f in F.values() for q in f.Pads() if q.GetAttribute()==p.PAD_ATTRIB_PTH]+[mm(v.GetWidth()-v.GetDrill())/2 for v in b.GetTracks() if v.GetClass()=='PCB_VIA']); ck('Kupferring um jedes Loch',ring>=JLC['kupferring_min']-.001,f'mindestens {ring:.2f} mm')
H_=[(mm(q.GetPosition().x),mm(q.GetPosition().y),mm(max(q.GetDrillSize().x,q.GetDrillSize().y))/2) for f in F.values() for q in f.Pads() if q.GetDrillSize().x]+[(mm(v.GetPosition().x),mm(v.GetPosition().y),mm(v.GetDrill())/2) for v in b.GetTracks() if v.GetClass()=='PCB_VIA']
dl=min(((u[0]-w[0])**2+(u[1]-w[1])**2)**.5-u[2]-w[2] for i,u in enumerate(H_) for w in H_[:i]); ck('Abstand von Loch zu Loch',dl>=JLC['loch_abstand_min'],f'mindestens {dl:.2f} mm')
br=min(mm(t.GetWidth()) for t in b.GetTracks() if t.GetClass()!='PCB_VIA'); ck('Leiterbahnbreite',br>=JLC['leiterbahn_min'],f'mindestens {br:.2f} mm'); lg=min(mm(t.GetWidth()) for t in b.GetTracks() if t.GetClass()!='PCB_VIA' and t.GetNetname() in('LOOP_GND','GLB_A','GLB_B')); ck('Leiterbahn fuer Fehlerstrom (LOOP_GND, D1 bis D4) 1,2 mm',lg>=JLC['leiterbahn_fehlerstrom_min']-1e-6,f'mindestens {lg:.2f} mm'); bb=b.GetBoardEdgesBoundingBox(); ck('Platinenmaß 54 x 64 mm',abs(mm(bb.GetWidth())-54.1)<.02 and abs(mm(bb.GetHeight())-64.1)<.02)
N=lambda r,k:F[r].FindPadByNumber(k).GetNetname(); ck('Richtung D1 bis D4 (1 = Strich)',N('D1','2')=='LOOP_GND' and N('D1','1')==N('D2','2') and N('D2','1')=='GND' and N('D3','2')=='GND' and N('D3','1')==N('D4','2') and N('D4','1')=='LOOP_GND')
b.BuildConnectivity(); k=b.GetConnectivity().GetUnconnectedCount(False); ck('Leiterbahnen vollstaendig',k==0,f'{k} offen')
fl=lambda s:float(s[:-2]); ck('Positionen',all(abs(fl(r['Mid X'])-mm(F[k].GetPosition().x))<.01 and abs(-fl(r['Mid Y'])-mm(F[k].GetPosition().y)-(3.75 if k=='RV1' else 0))<.01 for k,r in cpl.items()))
# Stiftlage der JLCPCB-Bauteilbibliothek (EasyEDA) je Bestellnummer, bei Drehung 0, in mm, y nach unten. Gedreht und auf die CPL-Position gesetzt muss jeder Stift auf dem gleichnamigen Pad liegen.
LIB={n_:{q[0]:(q[1],-q[2]) for q in t['pins']} for n_,t in HERST['teile'].items()}   # Herstellerdaten: y nach oben
def stifte(k):
    r=cpl[k]; w=math.radians(float(r['Rotation'])); nr=next(v for v in bom[k].values() if v in LIB); o=[]
    for n_,(x,y) in LIB[nr].items():
        if not F[k].FindPadByNumber(n_): continue   # Haltelaschen des Potis heissen auf der Platine MP
        q=F[k].FindPadByNumber(n_).GetPosition(); o.append(math.hypot(fl(r['Mid X'])+x*math.cos(w)+y*math.sin(w)-mm(q.x),-fl(r['Mid Y'])-x*math.sin(w)+y*math.cos(w)-mm(q.y)))
    return max(o)
fal=[k for k in cpl if stifte(k)>JLC['stift_auf_pad']]; ck('Drehung und Polung: jeder Stift der JLCPCB-Bibliothek auf seinem Pad',not fal,f'{len(cpl)} Teile'+(f', falsch: {fal}' if fal else ''))
W=lambda s:float(re.match(r'([\d.]+)',s)[1])*({'k':1e3}.get(re.match(r'[\d.]+(k?)',s)[1],1))
ck('Widerstandswerte',all(abs(W(bom[k]['Comment'])-ohmwert(F[k].GetValue()))<1e-6 for k in bom if k[0]=='R'))
plus=all(F[c].FindPadByNumber('1').GetNetname()[2]=='J' for c in('C2','C3','C4','C5')); ck('Pluspol der Elkos an den Buchsen',plus)
# Alle Lagen und Bohrdateien frisch aus der Platine exportieren und Zeile fuer Zeile vergleichen (ohne Datum)
t=tempfile.mkdtemp(); L_='F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
for a in (['gerbers','-l',L_,'--subtract-soldermask'],['drill','--format','excellon','--excellon-separate-th']): subprocess.run(['kicad-cli','pcb','export',a[0],'-o',t+'/',*a[1:],sys.argv[1]],capture_output=True)
kl=lambda s:[l for l in s.splitlines() if not re.match(r'(%TF|G04|; )',l)]; neu={re.sub('.*-','',f) for f in os.listdir(t) if not f.endswith('gbrjob')}; end={re.sub('.*-','',f):f for f in n}
bez=lambda f:re.sub('.*-','',f); dif=[e for e in sorted(neu) if e not in end or kl(z.read(end[e]).decode())!=kl(open(next(t+'/'+f for f in os.listdir(t) if bez(f)==e)).read())]
ck('Jede Gerber- und Bohrdatei = neuer Export der Platine',not dif and len(n)==len(neu)==10,f'{len(neu)} Dateien verglichen'+(f', anders: {dif}' if dif else ''))
rows=list(csv.DictReader(open(g('best*cpl*.csv')))); ck('Bestueckung: nur Oberseite, jedes Teil einmal',all(r['Layer']=='Top' and r['Mid X'].endswith('mm') and r['Mid Y'].endswith('mm') for r in rows) and len(rows)==len(cpl))
soll={'C1':('10nF 50V','C_1206'),'C2':('22uF 63V','CP_Elec_6.3x7.7'),'D1':('S3MA','D_SMA'),'D5':('SMF15CA','D_SOD-123F'),'SW1':('ATE2D-2M3-10-Z','ATE2D-2M3-10-Z'),'RV1':('10k log','R09542N0')}
ck('Text und Bauform in der Stueckliste',all(bom[r]['Comment'].startswith(c) and bom[r]['Footprint']==f for r,(c,f) in soll.items()) and all(bom[r]['Footprint']=='R_1206' for r in bom if r[0]=='R' and r!='RV1') and sum(1 for _ in csv.DictReader(open(g('stueck*.csv'))))==13)
# Verdrahtung, die am Pegel nicht auffaellt, und Aufdruck an den Hebeln
ck('Massen: Pin 1, H1, Potilaschen, R10 bis R13, C1, JP1, SEND OFF',[N(j,'1') for j in('J1','J2','J3','J4')]==['GND','LOOP_GND','LOOP_GND','GND'] and N('H1','1')=='GND' and all(q.GetNetname()=='GND' for q in F['RV1'].Pads() if q.GetNumber()=='MP') and all(N(r,'2')=='GND' for r in('R10','R11','R12','R13')) and [N(r,'1') for r in('R10','R11','R12','R13')]==['OUT2', 'OUT3', 'IN2', 'IN3'] and all({N(r,'1'),N(r,'2')}=={'GND','LOOP_GND'} for r in('C1','JP1','R4')) and N('SW3','3')==N('SW3','6')=='LOOP_GND' and N('RV1','2')==N('RV1','3'))
ck('Schutzdioden an der richtigen Masse',[(N(r,'1'),N(r,'2')) for r in('D5','D6','D7','D8')]==[('OUT2','GND'),('OUT3','GND'),('SND2','LOOP_GND'),('SND3','LOOP_GND')])
T_=[(q.GetText(),mm(q.GetPosition().x),mm(q.GetPosition().y),q.GetLayer()) for q in b.GetDrawings() if q.GetClass()=='PCB_TEXT']; near=lambda s,x,y,l=p.F_SilkS:min((((a-x)**2+(c-y)**2)**.5,a,c) for u,a,c,k in T_ if u==s and k==l)
def seite(s,k,t):   # Hebel zeigt vom geschlossenen Kontakt weg, der Aufdruck muss also gegenueber liegen
    c=F[s].GetPosition(); c=(mm(c.x),mm(c.y)); q=next((x for x in F[s].Pads() if x.GetNetname()==k),None); i=0 if s=='SW1' else 1
    if q is None: return False
    return (near(t,*c)[1+i]-c[i])*((mm(q.GetPosition().x),mm(q.GetPosition().y))[i]-c[i])<0
ck('Aufdruck passt zur Hebelrichtung',all(seite(*x) for x in (('SW5','INR2','0 dB'),('SW5','PI2','-34 dB'),('SW4','RTN2','0 dB'),('SW4','B2','-20 dB'),('SW3','IN2','ON'),('SW3','LOOP_GND','OFF'),('SW1','IN2','INPUT'),('SW1','RO2','RETURN'))))
ck('Ziffern und Namen an den Loetpunkten',all(near(k,*R(j,k),l)[0]<2.5 for j in('J1','J2','J3','J4') for k in '123' for l in(p.F_SilkS,p.B_SilkS)) and all(near(s,*R(j,'2'))[0]<3 for j,s in(('J1','INPUT'),('J2','SEND'),('J3','RETURN'),('J4','OUTPUT'))))
rp=t+'/drc.rpt'; p.WriteDRCReport(b,rp,p.EDA_UNITS_MILLIMETRES,True); arg={k for k in re.findall(r'^\[(\w+)\]',open(rp).read(),re.M)}-{'lib_footprint_issues','silk_over_copper'}; ck('DRC: kein Kurzschluss, kein zu kleiner Abstand',not arg,' '.join(sorted(arg)))
print('ERGEBNIS:','alles in Ordnung' if not bad else f'{bad} Fehler'); sys.exit(bool(bad))
