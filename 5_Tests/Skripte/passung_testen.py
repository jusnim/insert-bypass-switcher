"""Passen die Teile auch mit Druck- und Bauteiltoleranzen, und stimmen Modell, Doku und Bohrschablone ueberein?   (braucht cadquery und pdftotext)
python passung_testen.py platine.json"""
import cadquery as cq,sys,os,re,math,itertools,tempfile,subprocess,html
H=os.path.dirname(os.path.abspath(__file__)); PJ=sys.argv[1]; q=open(H+'/../../2_Quelldateien/Gehaeuse/gehaeuse_modell.py').read(); fehler=0
def bau(*opt):
    alt=sys.argv; sys.argv=['x',PJ,tempfile.mkdtemp(),*opt]; g={'__name__':'m'}; exec(q[:q.index('# ---------------------------------------------------------------- PRUEFUNG')],g); sys.argv=alt; return g
def melde(ok,t): global fehler; fehler+=not ok; print('ok    ' if ok else 'FEHLER',t,flush=True)
g=bau(); P=g['parts']; T,CW,CH,CD=g['T'],g['CW'],g['CH'],g['CD']; Y0,Y1,SH=g['Y0'],g['Y1'],g['SH']; SX,SZ=g['SX'],g['SZ']; GEH,DEC=P['Gehaeuse'],P['Deckel']
d_=lambda a,b:a.val().distance(b.val()); vol=lambda a,b:sum(o.Volume() for o in a.intersect(b).vals())
# 1. Loecher: exportierte STEP-Datei gegen Tabelle in der Doku und gegen die Bohrschablone
E=cq.importers.importStep(H+'/../../2_Quelldateien/Gehaeuse/gehaeuse.step'); L=set()
for e in E.edges('%CIRCLE').vals():
    c,r,n=e.arcCenter(),e.radius(),e.normalAt() if hasattr(e,'normalAt') else None; b=e.BoundingBox()
    if abs(b.zmax-b.zmin)<1e-3 and (abs(c.z)<.01 or abs(c.z-CH)<.01): L.add(('Oben' if c.z>1 else 'Unten',round(c.x,2),round(c.y,2),round(2*r,2)))
    if abs(b.ymax-b.ymin)<1e-3 and abs(c.y)<.01: L.add(('Vorne',round(c.x,2),round(CH-c.z,2),round(2*r,2)))
L={l for l in L if not (l[3]==4 and l[1] in (2,CW-2))}   # runde Gehaeuseecken
z=lambda s:float(s.replace(',','.')); doc=open(H+'/../../3_Dokumentation/4_Gehaeuse.md').read(); D=set()
for m in re.finditer(r'^\| [^|]*\((?:SW\d|RV1)\) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \|',doc,re.M): D.add(('Vorne',z(m[1]),z(m[2]),z(m[3])))
for n,s in (('Oben','Kombibuchsen'),('Unten','XLR'),('Unten','Klinke')):
    m=re.search(r'^\| '+s+r'[^|]*\| ([\d,]+) und ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| (?:Abstand (\d+) × (\d+))?',doc,re.M)
    for x in (z(m[1]),z(m[2])):
        D.add((n,x,z(m[3]),z(m[4])))
        if m[5]: D|={(n,x-a*z(m[5])/2,z(m[3])+(a if n=='Oben' else -a)*z(m[6])/2,3.2) for a in (1,-1)}
melde(L==D and len(L)==19,f'{len(L)} Bohrungen: STEP-Datei = Tabelle in der Doku'+(f' {sorted(L^D)[:6]}' if L!=D else ''))
alt=sys.argv; tf=tempfile.mktemp('.svg'); sys.argv=['x',tf]; exec(open(H+'/../../2_Quelldateien/Gehaeuse/bohrschablone.py').read(),{}); sys.argv=alt
C=[tuple(map(float,m)) for m in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" fill="none" stroke="#000"',open(tf).read())]
B_={('Vorne',round(x-15,2),round(y-38,2),round(2*r,2)) if x<80 else ('Oben',round(x-100,2),round(68-(y-38),2),round(2*r,2)) if x<170 else ('Unten',round(x-185,2),round(y-38,2),round(2*r,2)) for x,y,r in C}
melde(B_==L,'Bohrschablone = STEP-Datei'+(f' {sorted(L^B_)[:6]}' if L!=B_ else ''))
melde(not any(abs(a[1]-a2[1])<1e-6 and a!=a2 and a[:3]==a2[:3] for a,a2 in itertools.combinations(L,2)) and all(any(abs(l[1]-g['PX'](g['D']['pos'][r][0]))<.01 and abs(l[2]-3-g['D']['pos'][r][1])<.01 for l in L if l[0]=='Vorne') for r in ('SW1','SW3','SW4','SW5')),'Loecher liegen genau vor Schaltern der Platine')
steg=min(math.dist(a[1:3],b[1:3])-(a[3]+b[3])/2 for a,b in itertools.combinations(L,2) if a[0]==b[0]); melde(steg>=1.2,f'schmalster Steg zwischen zwei Loechern {steg:.1f} mm')
# 2. Hebel in beiden Stellungen, Platine 0,3 mm verschoben, Loecher 0,3 mm kleiner gedruckt
k=bau('--druck=-0.3'); KG=k['parts']['Gehaeuse']; hebel={}
for r in ('SW1','SW3','SW4','SW5'):
    X,Z=g['SWP'][r]; h=next(a for a,f in g['farbe'][r] if f=='chrom'); ax=((X,Y0-10.77,Z),(X,Y0-10.77,Z+1)) if r=='SW1' else ((X,Y0-10.77,Z),(X+1,Y0-10.77,Z)); w=[h,h.rotate(*ax,26),h.rotate(*ax,-26)]
    w.sort(key=lambda s:abs((s.val().BoundingBox().xmin+s.val().BoundingBox().xmax)/2-X)+abs((s.val().BoundingBox().zmin+s.val().BoundingBox().zmax)/2-Z)); hebel[r]=w[:2]
m=min(d_(h.translate((a,0,b)),KG) for r in hebel for h in hebel[r] for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))); melde(m>.1,f'Hebel streifen nie: 8 Stellungen, Platine 0,3 mm verschoben, Loch 0,3 mm kleiner: noch {m:.2f} mm Luft')
rein=max(math.dist((v.X,v.Z),g['SWP'][r]) for r in hebel for h in hebel[r] for v in h.val().Vertices()); rein=max(rein,max(max(abs(h.val().BoundingBox().xmax-g['SWP'][r][0]),abs(h.val().BoundingBox().xmin-g['SWP'][r][0]),abs(h.val().BoundingBox().zmax-g['SWP'][r][1]),abs(h.val().BoundingBox().zmin-g['SWP'][r][1])) for r in hebel for h in hebel[r]))
melde(k['LH']-rein>.05,f'schraege Hebel gehen beim Einschieben durch: brauchen {2*rein:.1f} mm, kleinstes Loch {2*k["LH"]:.1f} mm')
# 3. Bedienung: Knopf und Hebel kommen sich nicht in die Quere
rk=max(P['Knopf'].val().BoundingBox().xlen,P['Knopf'].val().BoundingBox().zlen)/2+.2; kn=cq.Workplane('XZ',origin=(SX,g['KU'],SZ)).circle(rk).extrude(13.5); m,r=min((d_(kn,h),r) for r in hebel for h in hebel[r]); melde(m>4,f'Knopf bis zum naechsten Hebel ({r}), alle Stellungen: {m:.1f} mm Platz')
m=min(d_(a,b) for r,s in itertools.combinations(hebel,2) for a in hebel[r] for b in hebel[s]); melde(m>8,f'Hebel zu Hebel mindestens {m:.1f} mm')
f=cq.Workplane('XZ',origin=(SX,0,SZ)).circle(3.5+.0).extrude(-1); luft=g['KU']; luft=-g['KU']; melde(luft-.3-.15>0,f'Knopf bis Front {luft:.1f} mm, im unguenstigsten Fall (Poti 0,3 mm kuerzer, Abstand 0,15) {luft-.45:.2f} mm')
rl=re.search(r'\*\*etwa ([\d,]+) mm Abstand zur Front\*\* behalten \(beim Metallgehäuse ([\d,]+) mm\)',open(H+'/../../README.md').read()); ra,rm=[float(x.replace(',','.')) for x in rl.groups()]
melde(ra-(12.5-10-2)>=.4 and rm-(12.5-10-1.5)>=.4,f'Knopfabstand der README ({ra} und {rm} mm) haelt 0,5 mm Luft zum Gewinde des Potis, das 0,5 und 1,0 mm vor der Front endet')
tief=g['KU']-(SH-12.5); melde(9.6-.14>=tief+.5,f'Achse stoesst im Knopf nicht an: steckt {tief:.1f} mm (+0,5), Bohrung 9,6 mm')
# 4. Tiefe zwischen Front und Platine (10 mm Pfosten, 0,3 mm kuerzer gedruckt)
tiefen={'Elko':Y0-min(P[c].val().BoundingBox().ymin for c in ('C2','C3','C4','C5'))+.3,'Schaltergehaeuse':8.0+.3,'Poti ohne Gewinde':Y0-g['SH']+.3,'Loetreste':1}; m=max(tiefen.values()); melde(10-.3-m>.3,f'hoechstes Bauteil {m:.1f} mm, Platz {10-.3:.1f} mm')
gb=g['gew'].val().BoundingBox(); melde(Y0-gb.ymin>Y0-T+.2,'Gewinde des Potis steckt im 8-mm-Loch'); melde(8-.3-gb.xlen>.5,'8-mm-Loch bleibt auch enger gedruckt groesser als das M7-Gewinde')
# 5. Stecker (Durchmesser angenommen: XLR 20, Klinke 16) nebeneinander, auch neben Schrauben, Mutter und PUSH-Taste
ST={}
for n,X in zip(('INPUT','RETURN'),g['XS']): ST[n]=g['Cz'](X,g['TOPY'],CH+9,CH+60,10)
for n,X in zip(('SEND','OUTPUT'),g['XS']): ST['XLR '+n]=g['Cz'](X,g['XLRY'],-60,-6,10); ST['Klinke '+n]=g['Cz'](X,g['JACKY'],-60,-9,8)
m=min(d_(a,b) for (x,a),(y,b) in itertools.combinations(ST.items(),2)); melde(m>5,f'alle 6 Stecker gleichzeitig: {m:.1f} mm Abstand')
m=min((d_(s,P[p]),n,p) for n,s in ST.items() for p in P if p.startswith(('Schraube','Ring','XLR')) and p.split()[-1]!=n.split()[-1] and not (n.startswith('XLR') and p.startswith('XLR'))); melde(m[0]>1,f'Stecker zu fremden Teilen: {m[0]:.1f} mm ({m[1]} – {m[2]})')
m=min((d_(kn,ST[n]),n) for n in ST); melde(m[0]>10,f'Knopf zu Steckern {m[0]:.0f} mm')
# 6. Schrauben: Laenge und Eingriff
rd=open(H+'/../../1_Bestellung/README.md').read(); lang=lambda t,m:float(re.search(r'\| '+t+r' \| [^|]*?'+m+r' × (\d+) mm',rd)[1])
S_=[('XLR: Senkkopf M3 mit Mutter',lang('Schraube und Mutter für die XLR-Buchsen','M3'),2+T+2.4,8.8),('Platine: M2,5',lang('Schraube für die Platine','M2,5'),1.6+3.5,1.6+6),('Deckel: M2,5',lang('Schraube für den Deckel','M2,5'),T+g['LF']+2.5,T+8),('Kombibuchse: Blechschraube 2,9',lang('Schraube für die Kombibuchsen','2,9'),T+4,T+7)]
for n,l,mn,mx in S_: melde(mn<=l<=mx,f'{n} x {l:g} laut README: braucht mindestens {mn:.1f} mm, hoechstens {mx:.1f} mm')
melde(vol(DEC,GEH)<.01 and vol(k['parts']['Deckel'],KG)<.01,f'Deckel passt, auch 0,3 mm enger gedruckt (Luft {g["LF"]:.2f} und {k["LF"]:.2f} mm je Seite)')
# 7. Platine und Loetstellen hinten: 3,5 mm lange Stifte gegen Buchsen
hin=None
for r,pp in g['D']['pads'].items():
    if r[:2] in ('SW','RV') or r[0]=='J' and r!='JP1':
        for a,b in pp: c=g['Cy'](g['PX'](a),g['PZ'](b),Y1,Y1+3.5,1.35); hin=c if hin is None else hin.add(c)
hin=cq.Workplane(cq.Compound.makeCompound(hin.vals())); m,n=min((d_(hin,P[n]),n) for n in P if n.startswith(('XLR','Klinke','Buchse','Mutter'))); melde(m>.4,f'Stifte und Loetstellen hinter der Platine (3,5 mm) bis {n}: {m:.1f} mm')
# 8. Druck: Wandstaerken, dichte Koerper
for n,s in (('Gehaeuse',GEH),('Deckel',DEC)): melde(s.val().isValid() and len(s.solids().vals())==1,f'{n}: ein zusammenhaengender, gueltiger Koerper')
rp=[f._geomAdaptor().Cylinder() for f in GEH.faces('%CYLINDER').vals()]; rp=[c.Radius() for c in rp if abs(c.Axis().Direction().Y())>.9 and any(abs(c.Axis().Location().X()-g['PX'](a))+abs(c.Axis().Location().Z()-g['PZ'](b))<.01 for a,b in g['D']['holes'])]; wp=max(rp)-min(rp)
melde(T>=1.5 and wp>=1.4,f'Wand {T:.1f} mm, Wand der Pfosten {wp:.2f} mm (JLC3DP raet zu 1,5 mm: Schrauben nur handfest)')
# 9. Namen: INPUT/RETURN, SEND/OUTPUT ueberall auf derselben Seite wie auf der Platine
bs=tempfile.mkdtemp(); alt=sys.argv; sys.argv=['x',bs]; exec(open(H+'/../../2_Quelldateien/Gehaeuse/beschriftung.py').read(),{}); sys.argv=alt; BE=H+'/../../2_Quelldateien/Gehaeuse/beschriftung/'
melde(all(open(BE+f).read()==open(bs+'/'+f).read() for f in ('vorne.svg','oben.svg','unten.svg','links.svg')),'Beschriftung in 2_Quelldateien/Gehaeuse ist aktuell')
wo=lambda t,n:[float(x) for x in re.findall(r'<text x="([\d.]+)"[^>]*>'+n+'</text>',t)]; J_={'INPUT':'J1','RETURN':'J3','SEND':'J2','OUTPUT':'J4'}; pads=g['D']['pads']; bt=open(tf).read(); ok_=True
for n,j in J_.items():
    links=pads[j][1][0]<pads['J3' if j=='J1' else 'J1' if j=='J3' else 'J4' if j=='J2' else 'J2'][1][0]; X=16 if links else 44; f='oben.svg' if j in ('J1','J3') else 'unten.svg'; x0=100 if f[0]=='o' else 185
    ok_&=wo(open(BE+f).read(),n)==[X] and any(abs(x-x0-X)<.01 for x in wo(bt,n)) and abs(P[('Buchse ' if f[0]=='o' else 'XLR ')+n].val().BoundingBox().center.x-X)<1
melde(ok_,'INPUT, RETURN, SEND, OUTPUT: Modell, Beschriftung und Bohrschablone auf der Seite der Platinenanschluesse')
# 10. Pfosten, Deckelschrauben, Aussenmass, Aktualitaet der exportierten Dateien
def zyl(s): return {(round(c.Radius(),2),abs(round(c.Axis().Direction().X())),abs(round(c.Axis().Direction().Y())),round(c.Axis().Location().X(),2),round(c.Axis().Location().Y(),2),round(c.Axis().Location().Z(),2)) for c in (f._geomAdaptor().Cylinder() for f in s.faces('%CYLINDER').vals())}
zg,zd=zyl(GEH),zyl(DEC); po=sorted((c[3],c[5]) for c in zg if c[0]==1.05 and c[2]==1); so=sorted((round(g['PX'](a),2),round(g['PZ'](b),2)) for a,b in g['D']['holes'])
melde(po==so and len(so)==4,f'{len(po)} Pfosten mit 2,1-mm-Bohrung genau hinter den Loechern der Platine'); melde(abs(Y0-T-10)<1e-6,'Pfosten 10 mm lang')
melde({c[4:] for c in zg if c[1]==1 and c[0]==1.45}=={c[4:] for c in zd if c[1]==1 and c[0]==1.05}!=set(),'Deckelschrauben: Loch im Gehaeuse fluchtet mit der Lasche')
u,v=GEH.val().BoundingBox(),DEC.val().BoundingBox(); melde([round(a,2) for a in (u.xlen,u.zlen,v.xlen,v.zlen,max(u.ymax,v.ymax)-u.ymin)]==[60,70,60,70,68],'Aussenmass 60 x 70 x 68 mm, Deckel buendig')
import numpy as np
def stl(f): a=np.fromfile(f,dtype=np.uint8)[84:].reshape(-1,50)[:,12:48].copy().view('<f4').reshape(-1,3,3).astype(float); return abs(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6),a.reshape(-1,3).min(0),a.reshape(-1,3).max(0),set(map(tuple,(np.round(a.reshape(-1,3),2)+0.).tolist()))   # Volumen, Grenzen, alle Eckpunkte (merkt gespiegelte und verschobene Loecher)
tb=tempfile.mkdtemp(); okk=True
for n,s in (('gehaeuse',GEH),('deckel',DEC)):
    e=cq.importers.importStep(f'{H}/../../2_Quelldateien/Gehaeuse/{n}.step'); okk&=abs(e.val().Volume()-s.val().Volume())<.5 and abs(vol(s,e)-s.val().Volume())<.5
    cq.exporters.export(s,f'{tb}/{n}.stl',tolerance=.05); A_,B2=stl(f'{H}/../../1_Bestellung/JLC3DP/{n}.stl'),stl(f'{tb}/{n}.stl'); okk&=abs(A_[0]-B2[0])<.5 and A_[3]==B2[3] and np.allclose(A_[1],B2[1],atol=.02) and np.allclose(A_[2],B2[2],atol=.02)
melde(okk,'gehaeuse und deckel (STEP und STL) sind aktuell')
tab=[t for t in re.findall(r'>([^<]+)</text>',bt)]; sl=[tab[i:i+3] for i,t in enumerate(tab) if t.startswith(('Vorne: ','Oben: ','Unten: '))]; zahl=lambda t:[float(x.replace(',','.')) for x in re.findall(r'[\d,]*\d',t)]
melde(len(sl)==8 and all(any(l[0]==a.split(':')[0] and abs(l[1]-x)<.01 and abs(l[2]-zahl(c)[0])<.01 and l[3]>4 for l in L) for a,b,c in sl for x in zahl(b)),'Zahlentabelle auf der Bohrschablone stimmt')
hh=[(float(a)-15,float(b)-38) for a,b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="2.5"',bt)]; melde(sorted((round(a,2),round(CH-b,2)) for a,b in hh)==so,'H1 bis H4 auf der Bohrschablone stimmen')
pt=subprocess.run(['pdftotext','-layout',H+'/../../2_Quelldateien/Gehaeuse/bohrschablone_1zu1.pdf','-'],capture_output=True,text=True).stdout; wort=lambda s:sorted(re.sub(r'\s','',s)); melde(wort(pt)==wort(''.join(html.unescape(t) for t in re.findall(r'>([^<>]+)</text>',bt))),'Bohrschablone als PDF ist aktuell (gleicher Text und gleiche Zahlen)')
print('ERGEBNIS:','alles passt' if not fehler else f'{fehler} Fehler'); sys.exit(bool(fehler))
