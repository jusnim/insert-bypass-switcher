"""Baut modell.js fuer die 3D-Ansicht: python ansicht_bauen.py platine.json platine.png modellordner modell.js   (braucht cadquery, trimesh, pillow)"""
import sys,os,io,json,base64,runpy,subprocess,math,tempfile
import numpy as np,trimesh,cadquery as cq
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); PJ,PNG,MO,AUS=sys.argv[1:5]; tmp=tempfile.mkdtemp()
sys.argv=['x',PJ,tmp,'--modelle='+MO]; m=runpy.run_path(H+'/gehaeuse_modell.py',run_name='modell')
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool as XT,XCAFDoc_ColorSurf,XCAFDoc_ColorGen
from OCP.TDF import TDF_LabelSequence
from OCP.Quantity import Quantity_Color
def flaechen(f):       # Flaechen eines STEP mit ihrer Farbe
    d=TDocStd_Document(TCollection_ExtendedString('x')); r=STEPCAFControl_Reader(); r.SetColorMode(True); r.ReadFile(f); r.Transfer(d); st,ct=XT.ShapeTool_s(d.Main()),XT.ColorTool_s(d.Main()); q=TDF_LabelSequence(); st.GetFreeShapes(q)
    def g(s):
        c=Quantity_Color()
        for k in (XCAFDoc_ColorSurf,XCAFDoc_ColorGen):
            if ct.GetColor(s.wrapped,k,c): return c.Red(),c.Green(),c.Blue()
    for i in range(1,q.Length()+1):
        S=cq.Shape.cast(st.GetShape_s(q.Value(i)))
        for so in S.Solids(): 
            for fa in so.Faces(): yield fa,g(fa) or g(so) or g(S)
def material(key,fa,c):
    b=fa.BoundingBox(); x,y=(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2; r=math.hypot(x,y)
    if key=='combo': return 'silber' if b.zmin<-24.1 else 'stahl' if b.zmin>7.4 and y>7 else 'schwarz'
    if key=='klinke': return 'silber' if y<.1 and b.ymin<-1 or (b.xmax-b.xmin<1.2 and abs(x)>7 and b.ymax<5) else 'schwarz'
    if key=='xlr':
        pin=any(math.hypot(x-a,y-e)<.6 for a,e in((-4,0),(4,0),(0,-4),(-3.8,0),(3.8,0),(0,-3.8))) and b.xmax-b.xmin<3.4
        if pin or b.zmax<-16.4: return 'silber'
        if abs(b.zmin+2.8)<.03 and b.zmax<-2.7: return 'schwarz'   # Isolierkoerper
        return 'schwarz' if b.zmax<-9 and max(abs(b.xmin),abs(b.xmax),abs(b.ymin),abs(b.ymax))<8.3 or b.zmax<-16.2 else 'nickel'
    s=sum(c)/3 if c else .5
    if key=='CP': return 'elko' if s>.3 else 'schwarz'
    if key=='C': return 'zinn' if s>.3 else 'keramik'
    if key in('SMA','SOD'): return 'druck' if .3<s<.5 else 'zinn' if s>.5 else 'schwarz'
    return 'zinn' if .5<s<.7 else 'weiss' if s>.7 else 'widerstand'
def netz(fs,tol,smooth=.8):
    cq.Compound.makeCompound(fs).mesh(tol,.22); V,T,E=[],[],[]
    for fa in fs:
        v,f=fa.tessellate(tol,.22); T+=[[i+len(V) for i in q] for q in f]; V+=[p.toTuple() for p in v]; E+=[fa.normalAt().toTuple() if fa.geomType()=='PLANE' else (0,0,0)]*len(f)
    t=trimesh.Trimesh(V,T,process=False); t.merge_vertices(digits_vertex=4); E=np.array(E); eben=np.abs(E).sum(1)>0
    F,A=t.faces,t.area_faces; K=np.cross(t.triangles[:,1]-t.triangles[:,0],t.triangles[:,2]-t.triangles[:,0]); N=np.where(eben[:,None],E,K/np.maximum(np.linalg.norm(K,axis=1,keepdims=True),1e-12)); n=np.empty((len(F),3,3)); vf=t.vertex_faces
    for c in range(3): nb=vf[F[:,c]]; w=((N[nb]*N[:,None]).sum(2)>smooth)&(nb>=0); q=(N[nb]*(A[nb]*w)[...,None]).sum(1); n[:,c]=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9); n[eben,c]=E[eben]
    e=lambda a,ty:base64.b64encode(a.astype(ty).tobytes()).decode()
    return len(F),e(np.round(t.vertices[F].reshape(-1,3)*250),'<i2'),e(np.round(n.reshape(-1,3)*127),'i1')
geo={}; teile=[]; tri=0
def gruppe(key,L,tol):
    global tri; g={}
    for fa,ma in L: g.setdefault(ma,[]).append(fa)
    geo[key]=[]
    for ma,fs in g.items(): k,p,q=netz(fs,tol); tri+=k; geo[key].append([ma,p,q])
for n,s in m['parts'].items():
    if n in m['src']:
        key,t,ax,w,rz=m['src'][n]
        if key not in geo: gruppe(key,[(f,material(key,f,c)) for f,c in flaechen(f'{MO}/{key}.step')],.03)
        R=lambda a,g:cq.Location(cq.Vector(),cq.Vector(*a),g)
        T=(cq.Location(cq.Vector(*t))*R(ax,w)*R((0,0,1),rz)).wrapped.Transformation(); M=[T.Value(i,j) for j in range(1,5) for i in(1,2,3)]
    else:
        key=n; L=m['farbe'].get(n) or [(s,{'Pl':'platine','Ge':'gehaeuse','De':'gehaeuse'}.get(n[:2],'stahl'))]; gruppe(key,[(f,c) for q,c in L for f in q.faces().vals()],.03); M=None
    teile.append([n,key,M and [round(x,5) for x in M]])
uri=lambda b,t:f'data:image/{t};base64,'+base64.b64encode(b).decode()
im=Image.open(PNG).convert('RGB'); w=round(im.height*54/64); bild={}
for k,b in (('platine_vorn',(0,0,w,im.height)),('platine_hinten',(im.width-w,0,im.width,im.height))): o=io.BytesIO(); im.crop(b).resize((1296,1536),Image.LANCZOS).save(o,'JPEG',quality=86); bild[k]=uri(o.getvalue(),'jpeg')
subprocess.run([sys.executable,H+'/beschriftung.py',tmp],check=True)
for k in ('vorne','oben','unten','links'): bild[k]=uri(subprocess.run(['rsvg-convert','-w','1980' if k=='links' else '1800',f'{tmp}/{k}.svg'],check=True,capture_output=True).stdout,'png')
open(AUS,'w').write('// erzeugt von ansicht_bauen.py: Punkte in 1/250 mm\n'+''.join(f'const {a}={json.dumps(b)};\n' for a,b in (('GEO',geo),('TEILE',teile),('BILD',bild)))); print(tri,'Dreiecke',len(teile),'Teile',os.path.getsize(AUS)//1024,'KB')
