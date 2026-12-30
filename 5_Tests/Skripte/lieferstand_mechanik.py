"""Laeuft mit: python3 mit cadquery, trimesh, pillow.  lieferstand_mechanik.py
Bestelldateien des Gehaeuses, Gesamtmodell, Zeichnung als Bild gemessen, Masse gegen Herstellerangaben. Sollwerte: gemeinsam.py"""
import re,math,subprocess,tempfile,numpy as np,trimesh,cadquery as cq
from PIL import Image
from gemeinsam import *
Image.MAX_IMAGE_PIXELS=None; G=GEH; tmp=tempfile.mkdtemp(); ck=Pruefer(); BX,HX,TX=(AUSSEN[k] for k in 'BHT'); ST={n:cq.importers.importStep(BEST+n+'.step').val() for n in ('gehaeuse','deckel')}
M={}; NP=len([l for l in BOHR if 'Abstandshalter' in l[1]])
for n in ST:
    m=trimesh.load(G+n+'.stl'); m.merge_vertices(digits_vertex=4); M[n]=m; k=m.split(only_watertight=False); v=max(k,key=lambda q:q.volume); s=ST[n]; b=s.BoundingBox()
    ck(m.is_watertight and m.is_winding_consistent and len(k)==(1+NP if n=='gehaeuse' else 1),f'{n}.stl: dicht, Normalen nach aussen, {len(k)} Koerper',f'{len(m.faces)} Dreiecke')
    ck(abs(v.volume-s.Volume())/s.Volume()<.01 and np.allclose(v.extents,[b.xlen,b.ylen,b.zlen],atol=.02),f'{n}.stl: gleich gross wie die bestellte STEP-Datei in mm',str(v.extents.round(2)))
B=cq.importers.importStep(G+'box_komplett.step'); bb=B.val().BoundingBox(); ns=len(B.solids().vals()); ck(ns>=len(list(re.finditer(r'"C\d+"',open(H+'/ende_zu_ende_daten.json').read()))) and BX<=bb.xlen<=BX+4,'box_komplett.step enthaelt alle Teile',f'{ns} Koerper, {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm')
VB=[s.Volume() for s in B.solids().vals()]
for n in M: v=ST[n].Volume(); ck(min(abs(q-v) for q in VB)<.5,f'box_komplett.step enthaelt genau {n}.step')
# Strahlen durch jedes Loch der STL-Datei: frei auf Solldurchmesser, zu knapp daneben
g=M['gehaeuse']
def frei(o,d,r):
    a=np.linspace(0,2*np.pi,24,endpoint=False); u=np.cross(d,[1,.3,.2]); u/=np.linalg.norm(u); v=np.cross(d,u); P=np.array([np.array(o)+r*(np.cos(t)*u+np.sin(t)*v) for t in a]); return not any(treff(q,np.array(d,float),4.2) for q in P)
V0,E1,E2=g.triangles[:,0],g.triangles[:,1]-g.triangles[:,0],g.triangles[:,2]-g.triangles[:,0]
def treff(o,d,tm):   # Strahl gegen alle Dreiecke
    h=np.cross(d,E2); a=(E1*h).sum(1); k=abs(a)>1e-9; f=np.where(k,1/np.where(k,a,1),0); q=o-V0; u=f*(q*h).sum(1); c=np.cross(q,E1); v=f*(c@d); t=f*(E2*c).sum(1); return bool((k&(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<tm)).any())
RI={'Vorne':(0,1,0),'Oben':(0,0,-1),'Unten':(0,0,1)}; ORT={'Vorne':lambda x,y:(x,-1,HX-y),'Oben':lambda x,y:(x,y,HX+1),'Unten':lambda x,y:(x,y,-1)}
for s_,n,x,y,d in BOHR:
    if 'Abstandshalter' in n: continue      # mit dem Einpressteil gefuellt
    ck(frei(ORT[s_](x,y),RI[s_],d/2-.06) and not frei(ORT[s_](x,y),RI[s_],d/2+.08),f'STL: {n} bei {x:g} offen mit {d:g} mm')
for art,name in (('KOMBI','Kombibuchsen'),('XLR','XLR'),('KLINKE','Klinke')): b=HERST['buchsen'][art]; l=LOCH(name)[0]; ck(b['loch_min']<=l[4]<=b['loch_min']+1,f'Loch {name} {l[4]:g} mm, Hersteller mindestens {b["loch_min"]:g} mm')
# Zeichnung: Kreise im PDF mit 100 % gemessen, Lage der drei Ansichten aus ihren Ueberschriften
PDF=BEST+'zeichnung_gehaeuse.pdf'; subprocess.run(['pdftoppm','-r','254','-f','1','-l','1','-singlefile','-gray',PDF,tmp+'/s'],check=True); I=np.asarray(Image.open(tmp+'/s.pgm')); ck(abs(I.shape[1]/10-297)<.2 and abs(I.shape[0]/10-210)<.2,'Zeichnung ist A4 quer',str(I.shape))
def kreis(x,y,r):   # Anteil dunkler Punkte auf dem Kreis (0,1-mm-Punkte)
    a=np.linspace(0,2*np.pi,360,endpoint=False); X=(10*(x+r*np.cos(a))).astype(int); Y=(10*(y+r*np.sin(a))).astype(int); return np.mean([I[max(0,v-1):v+2,max(0,u-1):u+2].min()<150 for u,v in zip(X,Y)])
W_=re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]+)</word>',subprocess.run(['pdftotext','-bbox','-l','1',PDF,'-'],capture_output=True,text=True).stdout); mm=25.4/72
dunkel=I<120; AN={}
for s_,w in (('Vorne','FRONT'),('Oben','TOP'),('Unten','BOTTOM')):
    x0,y1=next((float(a)*mm,float(d)*mm) for a,b,c,d,t in W_ if t==w); hoch=HX if s_=='Vorne' else TX; sp=next(k for k in range(int(y1*10)+25,int(y1*10)+100) if dunkel[k,int((x0+5)*10):int((x0+BX-5)*10)].mean()>.95); AN[s_]=(x0,sp/10,hoch)
for s_,n,x,y,d in BOHR: x0,y0,h=AN[s_]; X,Y=x0+x,y0+(TX-y if s_=='Oben' else y); q=max((kreis(X+a,Y+b,d/2),a,b) for a in (-.1,0,.1) for b in (-.1,0,.1)); ck(q[0]>.95 and kreis(X,Y,d/2+.6)<.5,f'PDF: {n} bei {x:g}, {d:g} mm an der richtigen Stelle',f'{q[0]:.2f}')
z=next(k for k in range(I.shape[0]-1,0,-1) if dunkel[k].mean()>.3); w=np.where(dunkel[z])[0]; ck(abs((w.max()-w.min())/10-100)<.4,'PDF: Kontrollstrecke ist 100 mm lang',f'{(w.max()-w.min())/10:.1f}')
ck.ende()
