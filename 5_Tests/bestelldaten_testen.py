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
smd={r for r,f in F.items() if any(q.GetAttribute()==p.PAD_ATTRIB_SMD for q in f.Pads()) and r!='JP1'}; HAND={'C2','C3','C4','C5'}   # werden paarweise ausgesucht und von Hand geloetet
ck('alle SMD-Teile enthalten, ausser C2 bis C5',smd-HAND==set(bom) and HAND<=smd)
fl=lambda s:float(s[:-2]); ck('Positionen',all(abs(fl(r['Mid X'])-mm(F[k].GetPosition().x))<.01 and abs(-fl(r['Mid Y'])-mm(F[k].GetPosition().y))<.01 for k,r in cpl.items()))
ck('Drehung',all((float(r['Rotation'])-F[k].GetOrientationDegrees())%360==0 for k,r in cpl.items()))
W=lambda s:float(re.match(r'([\d.]+)',s)[1])*({'k':1e3}.get(re.match(r'[\d.]+(k?)',s)[1],1))
V=lambda s:(lambda m:float(m[1]+('.'+m[3] if m[3] else ''))*(1e3 if m[2]=='k' else 1))(re.match(r'(\d+)([kR])(\d*)',s))
ck('Widerstandswerte',all(abs(W(bom[k]['Comment'])-V(F[k].GetValue()))<1e-6 for k in bom if k[0]=='R'))
plus=all(F[c].FindPadByNumber('1').GetNetname()[2]=='J' for c in('C2','C3','C4','C5')); ck('Pluspol der Elkos an den Buchsen',plus)
print('ERGEBNIS:','alles in Ordnung' if not bad else f'{bad} Fehler'); sys.exit(bool(bad))
