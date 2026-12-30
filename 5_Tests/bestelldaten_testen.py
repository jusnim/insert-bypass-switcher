"""Vergleicht Gerber-ZIP, Stueckliste und Bestueckung mit der Platine: python3 bestelldaten_testen.py platine.kicad_pcb bestellordner"""
import sys,zipfile,csv,glob,re,pcbnew as p
b=p.LoadBoard(sys.argv[1]); d=sys.argv[2]; mm=p.ToMM; bad=0
def ck(t,ok,x=''): global bad; bad+=not ok; print('ok    ' if ok else 'FEHLER',t,x)
g=lambda e:glob.glob(d+'/'+e)[0]; z=zipfile.ZipFile(g('gerber*.zip')); n=z.namelist()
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
def rawslot(e): return drl(e)
A=drl('-PTH.drl'); 
if any('G85' in z.read(x).decode() or 'G00' in z.read(x).decode() for x in n if x.endswith('-PTH.drl')):
    s=z.read([x for x in n if x.endswith('-PTH.drl')][0]).decode()
slots=sum(1 for q in pth if q[2]==1.2); ck('Bohrungen',same([q for q in A if q[2]!=1.2],[q for q in pth if q[2]!=1.2]) and same(drl('-NPTH.drl'),npth),f'{len(pth)} metallisiert (davon {slots} Langloecher), {len(npth)} ohne Metall')
bom={x:r for r in csv.DictReader(open(g('stueck*.csv'))) for x in r['Designator'].split(',')}; cpl={r['Designator']:r for r in csv.DictReader(open(g('best*cpl*.csv')))}; F={f.GetReference():f for f in b.GetFootprints()}
ck('Stueckliste = Bestueckung',set(bom)==set(cpl),f'{len(bom)} Bauteile')
smd={r for r,f in F.items() if any(q.GetAttribute()==p.PAD_ATTRIB_SMD for q in f.Pads()) and r!='JP1'}; SWI={'SW1','SW3','SW4','SW5'}; POT={'RV1'}
ck('alle SMD-Teile, Schalter und Poti enthalten',smd|SWI|POT==set(bom))
# JLCPCB-Nummern, einzeln im Katalog nachgesehen: Wert, Bauform, Nummer.
NR={'R1 R2':'C136889','R18 R19':'C17887','R4':'C17901','R7 R8':'C17936','R9':'C17957','R10 R11 R12 R13':'C25830','R14 R15 R16 R17':'C4064522','C1':'C1846','C2 C3 C4 C5':'C344075','D1 D2 D3 D4':'C48928301','D5 D6 D7 D8':'C123803','SW1 SW3 SW4 SW5':'C2921532','RV1':'C18213420'}
ck('JLCPCB-Nummern',{r:n for k,n in NR.items() for r in k.split()}=={r:x['JLCPCB Part #'] for r,x in bom.items()})
# Lochbild ATE2D: 2,54 x 2,54, Reihe 1-2-3 neben 4-5-6
R=lambda r,k:(lambda q:(round(mm(q.x),2),round(mm(q.y),2)))(F[r].FindPadByNumber(k).GetPosition()); ab=lambda r,k,l:round(sum((u-w)**2 for u,w in zip(R(r,k),R(r,l)))**.5,2)
ck('Schalter',all('ATE2D-2M3-10-Z' in bom[r]['Comment'] and [ab(r,*k) for k in('12','23','45','56','14','25','36')]==[2.54]*7 and all(mm(q.GetDrillSize().x)==.9 for q in F[r].Pads()) for r in SWI))
q=F['RV1'].GetPosition(); q=(mm(q.x),mm(q.y)); L_=sorted((round(mm(t.GetPosition().x)-q[0],2),round(mm(t.GetPosition().y)-q[1],2),round(mm(t.GetDrillSize().x),2),round(mm(t.GetDrillSize().y),2)) for t in F['RV1'].Pads() if t.GetNumber()=='MP')
ck('Poti: Lochbild R09542N0, Laschen 9,5 und Stifte 2,5 mm auseinander, 7,5 mm unter der Achse','R09542N0' in bom['RV1']['Comment'] and [tuple(round(u-w,2) for u,w in zip(R('RV1',k),q)) for k in '123']==[(-2.5,7.5),(0,7.5),(2.5,7.5)] and [x[:2] for x in L_]==[(-4.75,0),(4.75,0)] and all(1.8<=x[2]<=2 and 1.2<=x[3]<=1.4 for x in L_))
N=lambda r,k:F[r].FindPadByNumber(k).GetNetname(); ck('Richtung D1 bis D4 (1 = Strich)',N('D1','2')=='LOOP_GND' and N('D1','1')==N('D2','2') and N('D2','1')=='GND' and N('D3','2')=='GND' and N('D3','1')==N('D4','2') and N('D4','1')=='LOOP_GND')
b.BuildConnectivity(); k=b.GetConnectivity().GetUnconnectedCount(False); ck('Leiterbahnen vollstaendig',k==0,f'{k} offen')
fl=lambda s:float(s[:-2]); ck('Positionen',all(abs(fl(r['Mid X'])-mm(F[k].GetPosition().x))<.01 and abs(-fl(r['Mid Y'])-mm(F[k].GetPosition().y)-(3.75 if k=='RV1' else 0))<.01 for k,r in cpl.items()))
DR={'C2':180,'C3':180,'C4':180,'C5':180,'SW1':180,'SW3':90,'SW4':90,'SW5':90}; ck('Drehung (Elkos und Schalter wie im JLCPCB-Modell)',all((float(r['Rotation'])-F[k].GetOrientationDegrees()-DR.get(k,0))%360==0 for k,r in cpl.items()))
W=lambda s:float(re.match(r'([\d.]+)',s)[1])*({'k':1e3}.get(re.match(r'[\d.]+(k?)',s)[1],1))
V=lambda s:(lambda m:float(m[1]+('.'+m[3] if m[3] else ''))*(1e3 if m[2]=='k' else 1))(re.match(r'(\d+)([kR])(\d*)',s))
ck('Widerstandswerte',all(abs(W(bom[k]['Comment'])-V(F[k].GetValue()))<1e-6 for k in bom if k[0]=='R'))
plus=all(F[c].FindPadByNumber('1').GetNetname()[2]=='J' for c in('C2','C3','C4','C5')); ck('Pluspol der Elkos an den Buchsen',plus)
print('ERGEBNIS:','alles in Ordnung' if not bad else f'{bad} Fehler'); sys.exit(bool(bad))
