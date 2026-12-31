# platine_bild.py board out.png : picture of the front and the mirrored back
import sys,subprocess,os,tempfile
import numpy as np
from PIL import Image,ImageDraw
import pcbnew as p
src,out=sys.argv[1:3]; b=p.LoadBoard(src); D=700; BX=b.GetBoardEdgesBoundingBox(); BW,BH=round(p.ToMM(BX.GetWidth())),round(p.ToMM(BX.GetHeight())); t=tempfile.mkdtemp()
def lay(l):
    f=f'{t}/{l}'; subprocess.run(['kicad-cli','pcb','export','pdf','-l',l,'--black-and-white','-o',f+'.pdf',src],check=True,capture_output=True)
    s=D/25.4
    subprocess.run(['pdftoppm','-r',str(D),'-gray','-singlefile','-x',str(round(100*s)),'-y',str(round(60*s)),'-W',str(round(BW*s)),'-H',str(round(BH*s)),f+'.pdf',f],check=True)
    return 1-np.asarray(Image.open(f+'.pgm'),float)[...,None]/255
def side(c):
    cu,mask,silk,paste=(lay(f'{c}.{x}') for x in ('Cu','Mask','SilkS','Paste'))
    im=np.ones_like(cu)*np.array([66,115,64.]); mix=lambda im,a,col: im*(1-a)+np.array(col,float)*a
    im=mix(im,cu,(50,99,50)); im=mix(im,mask*cu,(204,204,204)); im=mix(im,paste*mask*cu,(155,155,155)); im=mix(im,silk*(1-mask),(238,238,238))
    return im
holes=[]
for f in b.GetFootprints():
    for q in f.Pads():
        d=q.GetDrillSize()
        if d.x: holes.append((q.GetPosition(),d.x,d.y))
for v in b.GetTracks():
    if v.GetClass()=='PCB_VIA': holes.append((v.GetPosition(),v.GetDrill(),v.GetDrill()))
def drill(im):
    s=D/25.4; Y,X=np.mgrid[:im.shape[0],:im.shape[1]]
    for c,w,h in holes:
        x,y=(p.ToMM(c.x)-100)*s,(p.ToMM(c.y)-60)*s; w,h=p.ToMM(w)*s,p.ToMM(h)*s; r=min(w,h)/2
        dx=np.maximum(abs(X-x)-(w/2-r),0); dy=np.maximum(abs(Y-y)-(h/2-r),0); im[dx*dx+dy*dy<r*r]=(50,50,50)
    return im
def aussen(im):   # Schlitze und Aussparungen ausschneiden: alles ausserhalb des Platinenumrisses wird weiss
    P=p.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(P); m=Image.new('L',(im.shape[1],im.shape[0]),0); z=ImageDraw.Draw(m); s=D/25.4
    eck=lambda q:[((p.ToMM(q.CPoint(i).x)-100)*s,(p.ToMM(q.CPoint(i).y)-60)*s) for i in range(q.PointCount())]
    for i in range(P.OutlineCount()):
        z.polygon(eck(P.Outline(i)),fill=255)
        for j in range(P.HoleCount(i)): z.polygon(eck(P.Hole(i,j)),fill=0)
    im[np.asarray(m)==0]=255; return im
f=aussen(drill(side('F'))); k=aussen(drill(side('B')))[:,::-1]; gap=np.full((f.shape[0],round(D*.07),3),255.)
im=Image.fromarray(np.hstack([f,gap,k]).clip(0,255).astype('uint8')); im.resize((2910,round(im.height*2910/im.width)),Image.LANCZOS).save(out,optimize=True)
