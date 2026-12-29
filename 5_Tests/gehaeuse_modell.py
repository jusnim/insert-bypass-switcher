"""3D-Modell der Box in mm mit Kollisionspruefung.   (braucht cadquery)
python gehaeuse_modell.py platine.json ausgabeordner [--wie-gezeichnet]
x: links->rechts, y: Front->Rueckseite, z: unten->oben. Masse aus den Herstellerzeichnungen, siehe TEILE."""
import sys,json,itertools,os
import cadquery as cq
D=json.load(open(sys.argv[1])); OUT=sys.argv[2]; OLD='--wie-gezeichnet' in sys.argv; os.makedirs(OUT,exist_ok=True)
CW,CH,CD=60,70,66; T=2.0        # Aussenmasse, Wand (3D-Druck)
GAP=8.7 if OLD else 9.0; PCB=1.6 # Abstandshalter, Platine
TOPY=37.1                       # Mitte Kombibuchsen ab Front
XLRY=29.9; JACKY=53.0 if OLD else 55.5
XS=(15.9,43.9) if OLD else (16,44); M=-1 if OLD else 1   # M=-1: Schraubloecher gespiegelt wie im Bild
B=lambda x0,x1,y0,y1,z0,z1:cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
Cz=lambda x,y,z0,z1,r:cq.Workplane('XY').center(x,y).circle(r).extrude(z1-z0).translate((0,0,z0))
Cy=lambda x,z,y0,y1,r:cq.Workplane('XZ').center(x,z).circle(r).extrude(-(y1-y0)).translate((0,y0,0))
PX=lambda x:3+x; PZ=lambda y:CH-3-y; Y0=T+GAP; Y1=Y0+PCB     # Platinenkoordinaten -> Box
parts={}; clear={}
# ---------------------------------------------------------------- TEILE
pcb=B(PX(0),PX(54),Y0,Y1,PZ(64),PZ(0))
for h in D['holes']: pcb=pcb.cut(Cy(PX(h[0]),PZ(h[1]),Y0-1,Y1+1,1.35))
parts['Platine']=pcb
HT={'C':8.0,'D':2.4,'R':.7}
def fbox(ref,w,h,t): x,y=D['pos'][ref][:2]; return B(PX(x)-w/2,PX(x)+w/2,Y0-t,Y0,PZ(y)-h/2,PZ(y)+h/2)
for ref,(x,y,rot,kind) in D['pos'].items():
    r=round(rot)%180==90
    if kind=='CP': parts[ref]=fbox(ref,6.6,6.6,8.0)
    elif kind=='SMA': parts[ref]=fbox(ref,*((2.8,5.2) if r else (5.2,2.8)),2.4)
    elif kind=='SOD': parts[ref]=fbox(ref,*((1.9,3.8) if r else (3.8,1.9)),1.2)
    elif kind=='1206': parts[ref]=fbox(ref,*((1.7,3.3) if r else (3.3,1.7)),.75 if ref[0]=='R' else 1.3)
SWP={}
for ref in ('SW1','SW3','SW4','SW5'):       # Multicomp B2/T2: 9.14 x 8.13 x 8.64, Buchse 5.59, Hebel 5.33
    x,y=D['pos'][ref][:2]; X,Z=PX(x),PZ(y); w,h=(8.13,9.14) if ref=='SW1' else (9.14,8.13)
    pins=[Cy(PX(a),PZ(b),Y0,Y0+3.3,.45) for a,b in D['pads'][ref]]
    s=B(X-w/2,X+w/2,Y0-8.13,Y0,Z-h/2,Z+h/2).union(Cy(X,Z,Y0-8.64,Y0-8.13,3.0)).union(Cy(X,Z,Y0-8.64-5.59,Y0-8.64,2.4))
    tip=(-3,0) if ref=='SW1' else (0,3)
    s=s.union(Cy(X,Z,Y0-19.56,Y0-14.2,1.27).rotate((X,Y0-14.2,Z),(X+1,Y0-14.2,Z) if tip[1] else (X,Y0-14.2,Z+1),12 if tip[1] else -12))
    for q in pins: s=s.union(q)
    parts[ref]=s; SWP[ref]=(X,Z)
SX,SZ=PX(D['shaft'][0]),PZ(D['shaft'][1])   # Alpha RV09AF: 9.8 x 11, 6.8 hoch, Achse 20 mm, 7 mm bis zu den Stiften
parts['RV1']=B(SX-5.5,SX+5.5,Y0-6.8,Y0,SZ-4.9,SZ+4.9).union(Cy(SX,SZ,Y0-20,Y0-6.8,3.04)).union(B(SX+5.5,SX+7.4,Y0-3,Y0+3.5,SZ-3,SZ+3).cut(B(SX+5,SX+6.6,Y0,Y0+9,SZ-4,SZ+4)))
parts['Knopf']=Cy(SX,SZ,-12,-.8,5.5).cut(Cy(SX,SZ,-10.5,0,3.05))
zi=CH-T
def combo(X):                                 # Neutrik NCJ6FI-S, von innen montiert, Verriegelung nach hinten
    y=TOPY; f=cq.Workplane('XY').box(27,30,7).edges('|Z').fillet(3).translate((X,y,zi-3.5))
    s=f.union(Cz(X,y,zi,zi+7,11.7)).union(B(X-12.5,X+12.5,y-15,y+12.5,zi-24,zi-7).edges('|Z').chamfer(4))
    s=s.union(Cz(X,y,zi-28.5,zi-24,8.5)).union(B(X-5,X+5,y+11,y+17,CH+6,CH+7.5))
    for a in (1,-1): s=s.cut(Cz(X-10*a*M,y+11.5*a,zi-8,zi+1,1.3))
    return s
def xlr(X):                                   # Neutrik NC3MD-L-1, von aussen montiert
    y=XLRY; s=cq.Workplane('XY').box(26,31,2).edges('|Z').fillet(2.5).translate((X,y,-1)).union(Cz(X,y,-4.7,-2,11.6)).union(Cz(X,y,0,16.3,11.6))
    for a,b in ((-3.8,0),(3.8,0),(0,3.8)): s=s.union(Cz(X+a,y+b,16.3,21.5,1.3))
    for a in (1,-1): s=s.cut(Cz(X-9.5*a*M,y-12*a,-3,1,1.6))
    return s
def jack(X):                                  # Neutrik NMJ6HCD2, Stifte zur Front (alt: nach hinten)
    y,d=JACKY,(1 if OLD else -1); lo,hi=sorted((y+8.14*d,y-7.53*d))
    s=B(X-9.1,X+9.1,lo,hi,T,T+20.61).union(Cz(X,y,T+20.61,T+23.5,5.5)).union(Cz(X,y,-1.2,T,5.6)).union(Cz(X,y,-1.2-3.74,0,7.85).cut(Cz(X,y,-9,1,3.2)))
    for sx in (-8.115,8.115):
        for k in (4,10.35,16.7): a,b=sorted((y+8.14*d,y+12.14*d)); s=s.union(B(X+sx-.4,X+sx+.4,a,b,T+k-.6,T+k+.6))
    return s
for n,X in zip(('INPUT','RETURN'),XS): parts['Buchse '+n]=combo(X)
for n,X in zip(('SEND','OUTPUT'),XS):
    parts['XLR '+n]=xlr(X); parts['Klinke '+n]=jack(X)
    for i,a in enumerate((1,-1)): parts[f'Mutter XLR {n} {i+1}']=Cz(X-9.5*a*M,XLRY-12*a,T,T+2.4,3.1).union(Cz(X-9.5*a*M,XLRY-12*a,T+2.4,T+3.2,1.5))
    for i,a in enumerate((1,-1)):
        Q='INPUT' if n=='SEND' else 'RETURN'; parts[f'Schraube {Q} {i+1}']=Cz(X-10*a*M,TOPY+11.5*a,zi,CH+2,1.24).union(Cz(X-10*a*M,TOPY+11.5*a,CH,CH+2,2.75))
# ---------------------------------------------------------------- GEHAEUSE
body=B(0,CW,0,CD-T,0,CH).edges('|Y').fillet(2).cut(B(T,CW-T,T,CD,T,CH-T))
for ref,(X,Z) in SWP.items(): body=body.cut(Cy(X,Z,-1,T+1,2.6))
body=body.cut(Cy(31.5,CH-21,-1,T+1,4.0))
for X in XS:
    body=body.cut(Cz(X,TOPY,zi-1,CH+1,11.95)).cut(Cz(X,XLRY,-1,T+1,11.9)).cut(Cz(X,JACKY,-1,T+1,5.75))
    for a in (1,-1): body=body.cut(Cz(X-10*a*M,TOPY+11.5*a,zi-1,CH+1,1.6)).cut(Cz(X-9.5*a*M,XLRY-12*a,-1,T+1,1.6))
for i,h in enumerate(D['holes']):
    X,Z=PX(h[0]),PZ(h[1]); post=Cy(X,Z,T-.5,Y0,2.5).cut(Cy(X,Z,T-.5+1,Y0+1,1.05)); body=body.union(post)
    parts[f'Schraube Platine {i+1}']=Cy(X,Z,Y1,Y1+1.7,2.4).union(Cy(X,Z,Y0-4.4,Y1,1.0))
lid=B(0,CW,CD-T,CD,0,CH).edges('|Y').fillet(2); LZ=(33,)
for X0,X1,s in ((T+.2,T+3.4,-1),(CW-T-3.4,CW-T-.2,1)):
    tab=B(X0,X1,CD-T-9,CD-T+.5,LZ[0]-6,LZ[0]+6); hx=0 if s<0 else CW
    hole=cq.Workplane('YZ').center(CD-T-5,LZ[0]).circle(1.05).extrude(8).translate((X0-1,0,0)); lid=lid.union(tab.cut(hole))
    body=body.cut(cq.Workplane('YZ').center(CD-T-5,LZ[0]).circle(1.45).extrude(6).translate((-1 if s<0 else CW-5,0,0)))
parts['Gehaeuse']=body; parts['Deckel']=lid
# ---------------------------------------------------------------- PRUEFUNG
near=lambda a,b,g:all(getattr(a,k+'min')-g<getattr(b,k+'max') and getattr(b,k+'min')-g<getattr(a,k+'max') for k in 'xyz')
bb={n:s.val().BoundingBox() for n,s in parts.items()}; hits=[]; tight=[]
def ok(a,b):   # gewollte Beruehrung: Schraube in ihrem Loch, Stift in seinem Loch
    s={a,b}
    if any(x.startswith('Schraube') for x in s) and ('Gehaeuse' in s or 'Platine' in s): return True
    if 'Platine' in s and any(x[:2] in('SW','RV') for x in s): return True
    return s=={'RV1','Knopf'} or any(x.startswith('Schraube '+n) and y=='Buchse '+n for n in('INPUT','RETURN') for x,y in((a,b),(b,a)))
for a,b in itertools.combinations(parts,2):
    if ok(a,b) or not near(bb[a],bb[b],1.0): continue
    v=parts[a].intersect(parts[b]).val(); vol=v.Volume() if v else 0
    if vol>.05: hits.append((a,b,vol))
    else:
        d=parts[a].val().distance(parts[b].val())
        if .001<d<.8: tight.append((d,a,b))
print('Stand:', 'wie im Gehaeusebild' if OLD else 'korrigiert'); print('Teile:',len(parts)); print('KOLLISIONEN:',len(hits))
for h in sorted(hits,key=lambda h:-h[2]): print('  %s <-> %s  %.1f mm3'%h)
print('Enger als 0,8 mm:'); [print('  %.2f mm  %s <-> %s'%t) for t in sorted(tight)]
print('Luft Kombibuchse -> Klinkenbuchse: %.1f mm'%parts['Buchse INPUT'].val().distance(parts['Klinke SEND'].val()))
print('Luft Kombibuchse -> XLR: %.1f mm'%parts['Buchse INPUT'].val().distance(parts['XLR SEND'].val()))
print('Luft Platine -> Kombibuchse: %.1f mm, -> XLR: %.1f mm'%(parts['Platine'].val().distance(parts['Buchse INPUT'].val()),parts['Platine'].val().distance(parts['XLR SEND'].val())))
print('Hebelbuchse steht vor der Front: %.1f mm, Potiachse: %.1f mm'%(8.64+5.59-GAP-T,20-GAP-T))
# Montage: Platine und Buchsen muessen durch die offene Rueckseite passen
print('Platine passt durch die Rueckseite:',54<CW-2*T and 64<CH-2*T)
asm=cq.Assembly()
for n,s in parts.items(): asm.add(s,name=n.replace(' ','_'))
if not OLD:
    cq.exporters.export(body,OUT+'/gehaeuse.step'); cq.exporters.export(lid,OUT+'/deckel.step'); cq.exporters.export(body,OUT+'/gehaeuse.stl',tolerance=.05); cq.exporters.export(lid,OUT+'/deckel.stl',tolerance=.05); asm.export(OUT+'/box_komplett.step')
    os.makedirs(OUT+'/teile',exist_ok=True)
    for n,s in parts.items(): cq.exporters.export(s,f"{OUT}/teile/{n.replace(' ','_')}.stl",tolerance=.05,angularTolerance=.2)
sys.exit(bool(hits) and not OLD)
