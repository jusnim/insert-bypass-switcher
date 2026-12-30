"""Laeuft mit: python3 mit cadquery, trimesh, pillow.  lieferstand_mechanik.py [repo]
Druckdateien, Gesamtmodell, Bohrschablone als Bild, Masse gegen Herstellerzeichnungen."""
import sys,os,re,math,subprocess,tempfile,numpy as np,trimesh,cadquery as cq
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
R=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); nf=0; G=R+'/4_Quelldateien/Gehaeuse/'; tmp=tempfile.mkdtemp()
def ck(ok,t,x=''): global nf; nf+=not ok; print(('ok     ' if ok else 'FEHLER ')+t,x,flush=True)
M={}
for n,ext in (('gehaeuse',(60,66,70)),('deckel',(60,None,70))):
    m=trimesh.load(R+'/1_Bestellung/JLC3DP/'+n+'.stl'); m.merge_vertices(digits_vertex=4); M[n]=m; s=cq.importers.importStep(G+n+'.step').val()
    ck(m.is_watertight and m.is_winding_consistent and m.volume>0 and m.body_count==1,f'{n}.stl: dicht, Normalen nach aussen, ein Koerper',f'{len(m.faces)} Dreiecke, {m.volume/1000:.1f} cm3')
    ck(abs(m.volume-s.Volume())/s.Volume()<.01 and np.allclose(sorted(m.extents),sorted([s.BoundingBox().xlen,s.BoundingBox().ylen,s.BoundingBox().zlen]),atol=.02) and max(m.extents)<71 and max(m.extents)>69,f'{n}.stl: mm, gleich gross wie STEP',str(m.extents.round(2)))
B=cq.importers.importStep(G+'box_komplett.step'); bb=B.val().BoundingBox(); ns=len(B.solids().vals()); ck(ns>=60 and 60<=bb.xlen<=64,'box_komplett.step enthaelt alle Teile',f'{ns} Koerper, {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm')
VB=[s.Volume() for s in B.solids().vals()]
for n in M: v=cq.importers.importStep(G+n+'.step').val().Volume(); ck(min(abs(q-v) for q in VB)<.5,f'box_komplett.step enthaelt genau {n}.step')
# Strahlen durch jedes Loch der gedruckten Datei: frei auf Solldurchmesser, zu knapp daneben
g=M['gehaeuse']
def frei(o,d,r):
    a=np.linspace(0,2*np.pi,24,endpoint=False); u=np.cross(d,[1,.3,.2]); u/=np.linalg.norm(u); v=np.cross(d,u); P=np.array([np.array(o)+r*(np.cos(t)*u+np.sin(t)*v) for t in a]); return not any(treff(q,np.array(d,float),4.2) for q in P)
V0,E1,E2=g.triangles[:,0],g.triangles[:,1]-g.triangles[:,0],g.triangles[:,2]-g.triangles[:,0]
def treff(o,d,tm):   # Strahl gegen alle Dreiecke
    h=np.cross(d,E2); a=(E1*h).sum(1); k=abs(a)>1e-9; f=np.where(k,1/np.where(k,a,1),0); q=o-V0; u=f*(q*h).sum(1); c=np.cross(q,E1); v=f*(c@d); t=f*(E2*c).sum(1); return bool((k&(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<tm)).any())
SOLL=[]
for x,z,d,n in ((9.5,21,5.8,'SW5'),(50.5,21,5.8,'SW4'),(39,49,5.8,'SW1'),(12,59.5,5.8,'SW3'),(36,21,8,'FINE')): SOLL.append((n,(x,-1,70-z),(0,1,0),d))
for X in (16,44):   # Zeichnungen: NCJ6FI-S 3102ST1728 (23,8; 20 x 23), NC3MD-L-1 3102St1016 (23,6; 19 x 24), NMJ6HFD2 (11,2)
    SOLL+=[('Kombi',(X,39.1,71),(0,0,-1),24.5),('XLR',(X,31.9,-1),(0,0,1),24.5),('Klinke',(X,57.5,-1),(0,0,1),11.5)]
    for a in (1,-1): SOLL+=[('Kombischraube',(X-10*a,39.1+11.5*a,71),(0,0,-1),3.2),('XLR-Schraube',(X-9.5*a,31.9-12*a,-1),(0,0,1),3.2)]
for n,o,d,D in SOLL: ck(frei(o,d,D/2-.06) and not frei(o,d,D/2+.08),f'STL: Loch {n} bei {o[0]:g} offen mit {D:g} mm')
rm=open(R+'/README.md',encoding='utf8').read(); mass={n:D for n,o,d,D in SOLL}
for t,D in (('Löcher der Schalterhebel',mass['SW5']),('Loch von FINE',mass['FINE']),('Schraublöcher der Buchsen',mass['XLR-Schraube']),('Pfosten innen',2.1)): m=re.search('aufbohren:.*?'+t+r' ([\d,]+) mm',rm); ck(m and float(m[1].replace(',','.'))==D,f'README: Aufbohrmass {t} {D:g} mm')
# Bohrschablone: Kreise im PDF mit 100 % gemessen
subprocess.run(['pdftoppm','-r','254','-singlefile','-gray',G+'bohrschablone_1zu1.pdf',tmp+'/s'],check=True); I=np.asarray(Image.open(tmp+'/s.pgm')); ck(abs(I.shape[1]/10-297)<.2 and abs(I.shape[0]/10-210)<.2,'Bohrschablone ist A4 quer',str(I.shape))
def kreis(x,y,r):   # Anteil dunkler Punkte auf dem Kreis (0,1-mm-Punkte)
    a=np.linspace(0,2*np.pi,360,endpoint=False); X=(10*(x+r*np.cos(a))).astype(int); Y=(10*(y+r*np.sin(a))).astype(int); return np.mean([I[max(0,v-1):v+2,max(0,u-1):u+2].min()<150 for u,v in zip(X,Y)])
for n,x,y,d in [(n,15+o[0],38+70-o[2],D) for n,o,dd,D in SOLL if dd==(0,1,0)]+[(n,100+o[0],38+68-o[1],D) for n,o,dd,D in SOLL if dd==(0,0,-1)]+[(n,185+o[0],38+o[1],D) for n,o,dd,D in SOLL if dd==(0,0,1)]: ck(kreis(x,y,d/2)>.95 and kreis(x,y,d/2+.6)<.5,f'PDF: Kreis {n} {d:g} mm an der richtigen Stelle',f'{kreis(x,y,d/2):.2f}')
z=I[1280-1:1280+2,:].min(0)<150; w=np.where(z)[0]; ck(z[152:1148].all() and abs(w.min()/10-15)<.3 and abs(w.max()/10-115)<.3,'PDF: Kontrollstrecke ist 100 mm lang',f'{(w.max()-w.min())/10:.1f}')
t=subprocess.run(['pdftotext','-layout',G+'bohrschablone_1zu1.pdf','-'],capture_output=True,text=True).stdout; ck('H1 Metall, H2 bis H4 Kunststoff' in t and re.search(r'Front ist unten.*Front ist oben',t,re.S),'PDF: Hinweise H1 Metall, Front unten (Oben), Front oben (Unten)')
wo={}
for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(H\d)</word>',subprocess.run(['pdftotext','-bbox',G+'bohrschablone_1zu1.pdf','-'],capture_output=True,text=True).stdout): wo.setdefault(m[5],[]).append(((float(m[1])+float(m[3]))/2*.3528-15,(float(m[2])+float(m[4]))/2*.3528-38))
H=[(6.4,12.6),(53.6,12.6),(6.4,41),(53.6,39.2)]; ck(len(wo)>=4 and all(any(math.dist(q,h)<2 for q in wo[f'H{i+1}']) for i,h in enumerate(H)),'PDF: H1 bis H4 am richtigen Loch',str(len(wo)))
doc=open(R+'/3_Dokumentation/4_Gehaeuse.md',encoding='utf8').read(); ck(all(s in doc for s in ('H1 und H2 | 6,4 und 53,6 | 12,6','H3 | 6,4 | 41 ','H4 | 53,6 | 39,2 ')),'Doku: H1 bis H4 wie Platine und Schablone')
print(f'ERGEBNIS: {nf} FEHLER'); sys.exit(bool(nf))
