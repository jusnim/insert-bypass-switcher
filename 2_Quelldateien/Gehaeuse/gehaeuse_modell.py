"""3D-Modell der Box in mm mit Kollisionspruefung.   (braucht cadquery)
python gehaeuse_modell.py platine.json ausgabeordner [--modelle=ordner]
--modelle: Originalmodelle der Hersteller aus modelle_laden.sh statt vereinfachter Koerper
x: links->rechts, y: Front->Rueckseite, z: unten->oben. Masse aus den Herstellerzeichnungen, siehe TEILE."""
import sys,json,itertools,os
import cadquery as cq
D=json.load(open(sys.argv[1])); DB=D['buchsen']; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
MOD=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--modelle=')),None)
CW,CH,CD=96,70,62; T=2.0        # Aussenmasse, Blech 5052 2 mm
GAP=10.0; PCB=1.6 # Abstandshalter, Platine
DR=next((float(a.split('=')[1]) for a in sys.argv if a.startswith('--toleranz=')),0)   # so viel mm groesser oder kleiner fertigt der Hersteller (Durchmesser, Spalt)
LB,LX,LH,LK,LF=(12.25+DR/2,11.25+DR/2,2.9+DR/2,5.75+DR/2,.3+DR/2)   # Lochradien: Kombibuchse, XLR, Schalterhebel (schraeg 2,63), Klinke; Luft zwischen Gehaeuse und Deckel
YC0=20.2; YC1=YC0+PCB           # Buchsenplatine: Vorderseite, Bestueckungsseite (nach hinten). 6,6 mm hinter der Schalterplatine, damit sich gegenueberliegende Loetstellen nicht beruehren
TOPY,XLRY,JACKY=YC1+15,YC1+12.5,YC1+8.29   # Achsen der Buchsen ab Front, laut Zeichnung so hoch ueber der Platine
B=lambda x0,x1,y0,y1,z0,z1:cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
Cz=lambda x,y,z0,z1,r:cq.Workplane('XY').center(x,y).circle(r).extrude(z1-z0).translate((0,0,z0))
Cy=lambda x,z,y0,y1,r:cq.Workplane('XZ').center(x,z).circle(r).extrude(-(y1-y0)).translate((0,y0,0))
PX=lambda x:3+x; PZ=lambda y:CH-3-y; QX=lambda x:CW-3-x;   # QX: Buchsenplatine, von hinten gesehen, deshalb gespiegelt
mitte=lambda ref,d:round(QX(sum(q[0] for q in DB['pads'][ref] if d(q))/max(1,sum(1 for q in DB['pads'][ref] if d(q)))),3)
XK=[mitte(n,lambda q:q[2]==1.2 and abs(q[1]-17.4)<.1) for n in ('J3','J4')]; XX=[mitte(n,lambda q:abs(q[1]-47.22)<.1) for n in ('J5','J6')]; XJ=[mitte(n,lambda q:1) for n in ('J7','J8')]
Y0=T+GAP; Y1=Y0+PCB     # Platinenkoordinaten -> Box
parts={}; farbe={}; src={}   # farbe: Koerper mit Farbe, src: Originalmodell mit Lage (Verschiebung, Achse, Winkel, Drehung)
def put(n,*L):
    s=L[0][0]
    for q,_ in L[1:]: s=s.union(q)
    parts[n]=s; farbe[n]=L
_c={}
def orig(n,key,t,ax=(0,0,1),w=0,rz=0):      # erst um z drehen, dann um ax, dann verschieben
    if key not in _c: _c[key]=cq.importers.importStep(f'{MOD}/{key}.step')
    parts[n]=_c[key].rotate((0,0,0),(0,0,1),rz).rotate((0,0,0),ax,w).translate(t); src[n]=(key,t,ax,w,rz)
# ---------------------------------------------------------------- TEILE
pcb=B(PX(0),PX(90),Y0,Y1,PZ(64),PZ(0)); eb,eh=D['ecke']
for h in D['holes']: pcb=pcb.cut(Cy(PX(h[0]),PZ(h[1]),Y0-1,Y1+1,1.45))
for x0,x1 in ((-1,eb),(90-eb,91)): pcb=pcb.cut(B(PX(x0),PX(x1),Y0-1,Y1+1,PZ(eh),PZ(-1)))   # Platz fuer die Laschen der Deckelschrauben
for (x0,y0),(x1,y1) in D['schlitze']: pcb=pcb.cut(B(PX(x0),PX(x1),Y0-1,Y1+1,PZ(y1),PZ(y0)))
parts['Platine']=pcb
bp=B(3,CW-3,YC0,YC1,PZ(64),PZ(0))
for (x0,y0),(x1,y1) in DB['schlitze']: bp=bp.cut(B(QX(x1),QX(x0),YC0-1,YC1+1,PZ(y1),PZ(y0)))
for ref in ('J3','J4','J5','J6','J7','J8'):
    for x,y,d in DB['pads'][ref]: bp=bp.cut(Cy(QX(x),PZ(y),YC0-1,YC1+1,d/2))
parts['Buchsenplatine']=bp
HT={'C':8.0,'D':2.4,'R':.7}
def fbox(ref,w,h,t):
    if ref in D['pos'] and ref!='J1' and ref!='J2': x,y=D['pos'][ref][:2]; return B(PX(x)-w/2,PX(x)+w/2,Y0-t,Y0,PZ(y)-h/2,PZ(y)+h/2)
    x,y=DB['pos'][ref][:2]; return B(QX(x)-w/2,QX(x)+w/2,YC1,YC1+t,PZ(y)-h/2,PZ(y)+h/2)
for ref in ('J1','J2'):   # Folienkabelstecker Hirose FH12, 2 mm hoch, mit offenem Riegel hoeher
    for n,q,xf,ya,yb in ((ref,D,PX,Y0-2,Y0),(ref+' hinten',DB,QX,YC1,YC1+2)):
        x,y,rot=q['pos'][ref][:3]; a,b=(-4.45,1.25) if round(rot)%360 else (-1.25,4.45); parts[n]=B(xf(x)-5.6,xf(x)+5.6,ya,yb,PZ(y+b),PZ(y+a))
for ref,(x,y,rot,kind) in [*D['pos'].items(),*DB['pos'].items()]:
    if ref[0]=='J': continue
    r=round(rot)%180==90
    if MOD and kind and ref in D['pos']: orig(ref,kind if kind!='1206' else ref[0],(PX(x),Y0,PZ(y)),(1,0,0),90,rot); continue
    if MOD and kind: parts[ref]=(_c.setdefault(k_:=kind if kind!='1206' else ref[0],cq.importers.importStep(f'{MOD}/{k_}.step') if k_ not in _c else _c[k_])).rotate((0,0,0),(0,0,1),rot).rotate((0,0,0),(1,0,0),90).rotate((0,0,0),(0,0,1),180).translate((QX(x),YC1,PZ(y))); src[ref]=(k_,(QX(x),YC1,PZ(y)),(1,0,0),90,rot,180); continue
    if kind=='CP': parts[ref]=fbox(ref,6.6,6.6,8.0)
    elif kind=='SMA': parts[ref]=fbox(ref,*((2.8,5.2) if r else (5.2,2.8)),2.4)
    elif kind=='SOD': parts[ref]=fbox(ref,*((1.9,3.8) if r else (3.8,1.9)),1.2)
    elif kind=='1206': parts[ref]=fbox(ref,*((1.7,3.3) if r else (3.3,1.7)),.75 if ref[0]=='R' else 1.3)
SWP={}
from math import sin,cos,pi
def dreh(q,X,Z,w): return q.rotate((X,0,Z),(X,1,Z),w)
for ref in ('SW1','SW3','SW4','SW5'):       # Nidec ATE2D-2M3: 5 x 9.5 x 8, Buchse d 4 x 4, Hebel d 2.5 x 6, 26 Grad Weg
    x,y=D['pos'][ref][:2]; X,Z=PX(x),PZ(y); W=90 if ref=='SW1' else 0   # W: Hebel nach links statt nach oben
    d=lambda q: dreh(q,X,Z,-W)
    case=d(B(X-2.3,X+2.3,Y0-7.4,Y0-.3,Z-4.4,Z+4.4))
    blech=d(B(X-2.5,X+2.5,Y0-8,Y0-7.4,Z-4.75,Z+4.75)).union(d(B(X-2.5,X+2.5,Y0-8,Y0-1.2,Z-4.75,Z-4.4))).union(d(B(X-2.5,X+2.5,Y0-8,Y0-1.2,Z+4.4,Z+4.75)))
    buchse=Cy(X,Z,Y0-12,Y0-8,2.0).cut(Cy(X,Z,Y0-13,Y0-11,1.6))
    hebel=cq.Workplane('XZ',origin=(X,Y0-10.77,Z)).circle(.8).workplane(offset=5.98).circle(1.25).loft().union(cq.Workplane('XY').sphere(1.25).translate((X,Y0-16.75,Z)))
    hebel=d(hebel.rotate((X,Y0-10.77,Z),(X+1,Y0-10.77,Z),-13))   # Drehpunkt 10,77 mm ueber der Platine, gemessen in der Nidec-Zeichnung
    fuss=None
    for a,b,_d in D['pads'][ref]: q=d(B(-.15,.15,Y0-.4,Y0+3.3,-.3,.3).translate((X,0,Z))).translate((PX(a)-X,0,PZ(b)-Z)); fuss=q if fuss is None else fuss.union(q)
    put(ref,(case,'schalter'),(blech,'stahl'),(buchse,'nickel'),(hebel,'chrom'),(fuss,'silber')); SWP[ref]=(X,Z)
SX,SZ=PX(D['shaft'][0]),PZ(D['shaft'][1])   # CTR R09542N0: 10.6 x 10.8, Schulter 7.5 vor der Platine, Buchse M7 x 5, Achse d 6 mit Flaeche, 12.5 ab Schulter
SH=Y0-7.5
geh=B(SX-5.3,SX+5.3,SH,Y0-3,SZ-6,SZ+4.8).edges('|Y').chamfer(.5).union(B(SX-1,SX+1,SH-.8,SH,SZ-6.4,SZ-5.6)); trag=B(SX-4.8,SX+4.8,Y0-3,Y0,SZ-5.6,SZ+4.8); stift=None
for a in (1,-1): geh=geh.union(B(SX+a*5.55-.5,SX+a*5.55+.5,Y0-3.6,Y0-.3,SZ-1.5,SZ+1.5)).union(B(SX+a*4.75-.75,SX+a*4.75+.75,Y0-.6,Y0+3.5,SZ-.5,SZ+.5))
for a in (-2.5,0,2.5):                      # eine Stiftreihe, 7,5 mm unter der Achse
        t0,z=2.7,-7.5; q=B(SX+a-.85,SX+a+.85,Y0-t0-.4,Y0-t0,SZ+z-.2,SZ-5.5).union(B(SX+a-.4,SX+a+.4,Y0-t0,Y0+3.5,SZ+z-.2,SZ+z+.2)); stift=q if stift is None else stift.union(q)
gew=Cy(SX,SZ,SH-5,SH,3.5)
achse=Cy(SX,SZ,SH-12.5,SH-5,3).cut(B(SX-4,SX+4,SH-13,SH-5.5,SZ-4,SZ-1.5))
put('RV1',(geh,'nickel'),(trag,'pertinax'),(stift,'silber'),(gew,'stahl'),(achse,'alu'))
KU=SH-5.4; KO=KU-13.5                       # Knopf Same Sky SPK-010A: d 11.03 x 13.5, sitzt vor der Gewindebuchse
kn=cq.Workplane('XZ',origin=(SX,KU,SZ)).circle(5.515).workplane(offset=13.5).circle(5.2).loft().faces('<Y').edges().fillet(.4)
nut=B(SX-.35,SX+.35,KO-1,KO+.1,SZ+2.04,SZ+6).union(B(SX-.35,SX+.35,KO-1,KU+1,SZ+5.1,SZ+6)); strich=nut.intersect(kn)   # Strich gegenueber der flachen Achsseite, am linken Anschlag auf 7 Uhr
kn=kn.cut(nut).cut(Cy(SX,SZ,KU-2.9,KU+1,3.5)).cut(Cy(SX,SZ,KU-9.6,KU,3).cut(B(SX-4,SX+4,KU-10,KU-2.9,SZ-4,SZ-1.5)))
put('Knopf',(kn,'knopf'),(strich,'strich'))
zi=CH-T
stifte=lambda ref,l=3.5:[(QX(x),PZ(y),d) for x,y,d in DB['pads'][ref] if d<1.5 or ref in ('J5','J6')]
def mitstift(s,ref):      # Loetstifte 3,5 mm lang
    for x,z_,d in stifte(ref): s=s.union(B(x-.3,x+.3,YC1-3.5,YC1+1.5,z_-.3,z_+.3))
    return s
def combo(X,ref):                             # Neutrik NCJ6FI-H, Verriegelung nach hinten
    y=TOPY; f=B(X-13.5,X+13.5,YC1,y+15,zi-7,zi).edges('|Z').fillet(3)
    s=f.union(Cz(X,y,zi,zi+7,11.7)).union(B(X-11.7,X+11.7,YC1,y+12.5,zi-25.4,zi-7).edges('|Z and >Y').chamfer(4)).union(B(X-5,X+5,y+11,y+16.1,zi+6,zi+7.5)).union(B(X-3,X+3,y+11,y+13,zi-1,zi+6.5))
    for a in (1,-1): s=s.cut(Cz(X-10*a,y+11.5*a,zi-8,zi+1,1.3))
    return mitstift(s,ref)
def xlr(X,ref):                               # Neutrik NC3MAH, von innen, A-Flansch
    y=XLRY; s=B(X-12.5,X+12.5,YC1,y+12.8,T,T+3.5).edges('|Z').fillet(2.4).union(Cz(X,y,T-2.7,T,10.9)).union(Cz(X,y,T,T+18.6,11)).cut(B(X-20,X+20,YC1-9,YC1,-5,30))
    for a in (1,-1): s=s.cut(Cz(X+9.9*a,y+9.9*a,T-1,T+9,1.3))
    return mitstift(s,ref)
def mutter(X):                                # Kunststoffmutter der NMJ6HFD2: Schluesselweite 15, 4,75 hoch, sitzt auf der 1,2-mm-Scheibe
    k=cq.Workplane('XY').polygon(6,15/cos(pi/6)).extrude(4.75).intersect(cq.Workplane('XY').circle(8.4).extrude(4.75).faces('<Z').chamfer(.6)).union(Cz(0,0,3.65,4.75,8.73))
    return k.cut(Cz(0,0,-1,6,5.56)).translate((X,JACKY,-5.95))
def jack_k(X):                                # Neutrik NMJ6HFD2-AU: Gewindenase aus Kunststoff, Stifte zur Platine
    y=JACKY; s=B(X-9.1,X+9.1,y-8.29,y+7.55,T,T+21).union(Cz(X,y,T+21,T+24,5.5)).union(Cz(X,y,T-7.4,T,5.55)).union(Cz(X,y,T-8.85,T-7.4,4.45)).cut(Cz(X,y,T-9,T+20,3.27))
    for sx in (-8.115,8.115):
        for k in (4.35,10.7,17.05): s=s.union(B(X+sx-.25,X+sx+.25,y-12.24,y-8.2,T+k-.5,T+k+.5))
    return s
def jack_o(X):                                # Originalmodell; die Mutter ist dort mit dem Gewinde verschmolzen und wird abgeschnitten
    q=[cq.Workplane(o) for o in cq.importers.importStep(f'{MOD}/klinke.step').solids().vals()]; Cx=lambda a,b,r:cq.Workplane('YZ').circle(r).extrude(b-a).translate((a,0,0))
    q[0]=q[0].intersect(Cx(-30,0,20).union(Cx(-1,10,5.55))); return [(p.rotate((0,0,0),(0,1,0),90).translate((X,JACKY,T)),'silber' if i else 'schwarz') for i,p in enumerate(q)]
kreuz=lambda x,y,z:B(x-1.3,x+1.3,y-.3,y+.3,z-.9,z+.9).union(B(x-.3,x+.3,y-1.3,y+1.3,z-.9,z+.9))
for n,X,ref in zip(('INPUT','RETURN'),XK,('J3','J4')):
    if MOD: orig('Buchse '+n,'combo',(X,TOPY,zi))
    else: parts['Buchse '+n]=combo(X,ref)
    for i,a in enumerate((1,-1)): x,y=X-10*a,TOPY+11.5*a; parts[f'Schraube {n} {i+1}']=Cz(x,y,zi-6,CH,1.24).union(Cz(x,y,CH,CH+2,2.75).faces('>Z').edges().chamfer(.5).cut(kreuz(x,y,CH+2)))
for n,X,XJ_,ref in zip(('SEND','OUTPUT'),XX,XJ,('J5','J6')):
    if MOD: orig('XLR '+n,'xlr',(X,XLRY,T),(0,1,0),180); put('Klinke '+n,*jack_o(XJ_)); put('Ring Klinke '+n,(mutter(XJ_),'schwarz')); put('Scheibe Klinke '+n,(Cz(XJ_,JACKY,-1.2,0,7.85).cut(Cz(XJ_,JACKY,-2,1,5.75)),'gummi'))
    else: parts['XLR '+n]=xlr(X,ref); parts['Klinke '+n]=jack_k(XJ_); parts['Ring Klinke '+n]=mutter(XJ_).union(Cz(XJ_,JACKY,-1.2,0,7.85).cut(Cz(XJ_,JACKY,-2,1,5.75)))
    for i,a in enumerate((1,-1)): x,y=X+9.9*a,XLRY+9.9*a; parts[f'Schraube XLR {n} {i+1}']=Cz(x,y,0,T+6,1.24).union(Cz(x,y,-2,0,2.75).faces('<Z').edges().chamfer(.5).cut(kreuz(x,y,-2)))
# ---------------------------------------------------------------- GEHAEUSE
# Zwei Blechteile, innen Biegeradius RI: Gehaeuse = Front, Boden und Seiten (Wanne); Deckel = Ober- und Rueckseite, liegt aussen auf
RI=1.7; RA=RI+T; RL=1.5; SP=LF; ZT=CH-T-SP; YR=CD-T-SP   # RL: Breite der Entlastungsschnitte; ZT, YR: Kanten der Wanne unter dem Deckel
def rohr(a,b,ax,sel):    # Kasten a..b mit gerundeten Kanten minus Innenraum: gebogenes Blech laengs der Achse ax
    q=B(a[0],b[0],a[1],b[1],a[2],b[2]).edges('|'+ax).edges(sel).fillet(RA); k={'X':(0,T,T),'Z':(T,T,0),'Y':(T,0,T)}[ax]
    return q.cut(B(a[0]+k[0],b[0]-k[0],a[1]+k[1],b[1]-k[1],a[2]+k[2],b[2]-k[2]).edges('|'+ax).edges(sel).fillet(RI))
raum=B(-1,CW+1,-1,YR,-1,ZT); KE=RA+.3    # KE: Eckausschnitt, wo zwei Biegungen zusammenlaufen
body=rohr((0,0,0),(CW,CD+20,CH),'Z','<Y').intersect(raum)
for x0,x1 in ((-1,KE),(CW-KE,CW+1)): body=body.cut(B(x0,x1,-1,KE,-1,KE))
body=body.cut(B(T,CW-T,-1,T+1,-1,KE))      # unten uebernimmt der Boden mit seiner Biegung
boden=rohr((T+SP,0,0),(CW-T-SP,CD+20,CH+20),'X','<Y').intersect(B(-1,CW+1,-1,YR,-1,KE))
for x0,x1 in ((-1,KE),(CW-KE,CW+1)): boden=boden.cut(B(x0,x1,-1,KE,-1,KE+1))
body=body.union(boden)
TV,TH,TB=(5.0,15.0),(30.0,41.0),(43.0,53.0); TL=11.0   # Laschen: oben (y von bis), hinten (z von bis), hinten unten (x von bis), Laenge
for li in (1,0):
    X=(lambda x0,x1:(x0,x1)) if li else (lambda x0,x1:(CW-x1,CW-x0))
    a,b=X(-1,RA+.2); body=body.cut(B(a,b,TV[0]-RL,TV[1]+RL,ZT-RA-.2,ZT+1)).cut(B(a,b,YR-RA-.2,YR+1,TH[0]-RL,TH[1]+RL))
    a,b=X(-1,TL)
    body=body.union(rohr((0,TV[0],-20),(CW,TV[1],ZT),'Y','>Z').intersect(B(a,b,0,CD,ZT-RA-.3,CH))).union(rohr((0,-20,TH[0]),(CW,YR,TH[1]),'Z','>Y').intersect(B(a,b,YR-RA-.3,CD,0,CH)))
body=body.cut(B(TB[0]-RL,TB[1]+RL,YR-RA-.2,YR+1,-1,T+.1)).union(rohr((TB[0],-20,0),(TB[1],YR,CH),'X','>Y').intersect(B(0,CW,YR-RA-.3,CD,-1,TL)))
body=body.cut(cq.Workplane('YZ').polyline([(YR+1,ZT+1),(YR+1,ZT-2.5),(YR-2.5,ZT+1)]).close().extrude(CW+2).translate((-1,0,0)))   # Ecke hinten oben schraeg, dort biegt der Deckel
for ref,(X,Z) in SWP.items(): body=body.cut(Cy(X,Z,-1,T+1,LH))
body=body.cut(Cy(SX,SZ,-1,T+1,4.0+DR/2))
lid=rohr((0,-20,-20),(CW,CD,CH),'X','>Y and >Z').intersect(B(-1,CW+1,0,CD+1,0,CH+1))
KB,KT=6.0,16.6                             # Aussparung fuer die PUSH-Taste: halbe Breite, bis so weit hinter der Buchsenmitte
for X in XK:
    lid=lid.cut(Cz(X,TOPY,zi-1,CH+1,LB)).cut(B(X-KB,X+KB,TOPY,TOPY+KT,zi-1,CH+1))
    for a in (1,-1): lid=lid.cut(Cz(X-10*a,TOPY+11.5*a,zi-1,CH+1,1.6))
for X,XJ_ in zip(XX,XJ):
    body=body.cut(Cz(X,XLRY,-1,T+1,LX)).cut(Cz(XJ_,JACKY,-1,T+1,LK))
    for a in (1,-1): body=body.cut(Cz(X+9.9*a,XLRY+9.9*a,-1,T+1,1.6))
for i,h in enumerate(D['holes']):         # Einpress-Abstandshalter M2,5 blind, buendig in der Front, 10 mm hoch ueber dem Blech
    X,Z=PX(h[0]),PZ(h[1]); body=body.cut(Cy(X,Z,-1,T+1,2.11))
    parts[f'Abstandshalter {i+1}']=Cy(X,Z,0,Y0,2.1).cut(Cy(X,Z,Y0-7,Y0+1,1.05))
    parts[f'Schraube Platine {i+1}']=Cy(X,Z,Y1,Y1+1.7,2.4).union(Cy(X,Z,Y0-3.4,Y1,1.0))
SO=[(7.5,sum(TV)/2),(CW-7.5,sum(TV)/2)]; SR=[(7.5,sum(TH)/2),(CW-7.5,sum(TH)/2),(sum(TB)/2,7.5)]   # Deckelschrauben oben (x,y) und hinten (x,z)
for i,(X,Y) in enumerate(SO):
    lid=lid.cut(Cz(X,Y,zi-1,CH+1,1.5+DR/2)); body=body.cut(Cz(X,Y,ZT-T-1,ZT+1,1.05)); parts[f'Schraube Deckel oben {i+1}']=Cz(X,Y,CH,CH+1.6,2.4).union(Cz(X,Y,CH-5,CH,1.04)).cut(kreuz(X,Y,CH+1.6))
for i,(X,Z) in enumerate(SR):
    lid=lid.cut(Cy(X,Z,CD-T-1,CD+1,1.5+DR/2)); body=body.cut(Cy(X,Z,YR-T-1,YR+1,1.05)); parts[f'Schraube Deckel hinten {i+1}']=Cy(X,Z,CD,CD+1.6,2.4).union(Cy(X,Z,CD-5,CD,1.04)).cut(kreuz(0,0,0).rotate((0,0,0),(1,0,0),90).translate((X,CD+1.6,Z)))
parts['Gehaeuse']=body; parts['Deckel']=lid
# ---------------------------------------------------------------- PRUEFUNG
near=lambda a,b,g:all(getattr(a,k+'min')-g<getattr(b,k+'max') and getattr(b,k+'min')-g<getattr(a,k+'max') for k in 'xyz')
bb={n:s.val().BoundingBox() for n,s in parts.items()}; hits=[]; tight=[]
def ok(a,b):   # gewollte Beruehrung: Schraube in ihrem Loch, Stift in seinem Loch
    s={a,b}
    if any(x.startswith('Schraube') for x in s) and ('Gehaeuse' in s or 'Platine' in s or 'Deckel' in s): return True
    if any(x.startswith('Abst') for x in s) and (s&{'Gehaeuse','Platine'} or any(x.startswith('Schraube Pl') for x in s)): return True
    if 'Platine' in s and any(x[:2] in('SW','RV') for x in s): return True
    if any(x.startswith('Ring') for x in s) and any(x.startswith(('Klinke','Scheibe')) for x in s): return True   # verschraubt
    if any(x.startswith('Schraube XLR') for x in s) and any(x.startswith('XLR') for x in s): return True
    if s&{'Gehaeuse','Buchsenplatine'} and any(x.startswith('XLR') for x in s) and MOD: return True   # Massefeder drueckt ans Blech, Rastnasen und Stift 3 sind im Modell dicker als das Loch laut Zeichnung (1,2 mm)
    return s=={'RV1','Knopf'} or any(x.startswith('Schraube '+n) and y=='Buchse '+n for n in('INPUT','RETURN') for x,y in((a,b),(b,a)))
for a,b in itertools.combinations(parts,2):
    if ok(a,b) or not near(bb[a],bb[b],1.0): continue
    v=parts[a].intersect(parts[b]).vals(); vol=sum(q.Volume() for q in v)
    if vol>.05: hits.append((a,b,vol))
    else:
        d=parts[a].val().distance(parts[b].val())
        if .001<d<.8: tight.append((d,a,b))
print('Teile:',len(parts)); print('KOLLISIONEN:',len(hits))
for h in sorted(hits,key=lambda h:-h[2]): print('  %s <-> %s  %.1f mm3'%h)
print('Enger als 0,8 mm:'); [print('  %.2f mm  %s <-> %s'%t) for t in sorted(tight)]
print('Luft Kombibuchse -> XLR: %.1f mm'%parts['Buchse INPUT'].val().distance(parts['XLR SEND'].val()))
print('Luft Stifte Schalterplatine -> Buchsenplatine: %.1f mm'%min(parts['Buchsenplatine'].val().distance(parts[n].val()) for n in ('SW1','SW3','SW4','SW5','RV1')))
print('Hebel steht vor der Front: %.1f mm, Potiachse: %.1f mm'%(18-GAP-T,20-GAP-T))
sitz=[('Platine',f'Abstandshalter {i}') for i in (1,2,3,4)]+[(f'Abstandshalter {i}','Gehaeuse') for i in (1,2,3,4)]+[(n,'Deckel' if n[0]=='B' else 'Gehaeuse') for n in parts if n.startswith(('Buchse ','XLR','Klinke'))]+[(n,'Buchsenplatine') for n in parts if n.startswith(('Buchse ','XLR','Klinke'))]
for a,b in sitz:   # liegt auf
    d=parts[a].val().distance(parts[b].val()); assert d<.12,f'{a} liegt nicht auf {b}: {d:.2f} mm'
if MOD:   # Schrauben treffen die Schraubloecher der Originalmodelle
    for n in parts:
        m=n.replace('Schraube ','Buchse ').rsplit(' ',1)[0] if n.startswith(('Schraube INPUT','Schraube RETURN')) else n[9:].rsplit(' ',1)[0] if n.startswith('Schraube XLR') else None
        if m: x=sum(q.Volume() for q in parts[n].intersect(parts[m]).vals()); print('  %s in %s: %.1f mm3 im Material'%(n,m,x)); assert x<12,f'{n} trifft das Schraubloch nicht'
v=sum(q.Volume() for q in kn.intersect(parts['RV1']).vals()); assert v<.01,f'Knopf klemmt auf der Achse: {v:.2f} mm3'
print('Knopf auf der Achse: %.1f mm tief'%(KU-(SH-12.5)))
print('Sitz: Platine und alle Buchsen liegen auf')
d=body.val().distance(lid.val()); print('Spalt Deckel -> Gehaeuse: %.2f mm'%d); assert abs(d-SP)<.02,'Spalt zwischen Deckel und Gehaeuse stimmt nicht'
for q in (body,lid): assert len(q.solids().vals())==1 and q.val().isValid(),'Blechteil haengt nicht zusammen'
assert all(parts['Gehaeuse'].val().distance(parts[r].val())>.3 for r in SWP),'Schalter streift das Gehaeuse'
asm=cq.Assembly()
for n,s in parts.items(): asm.add(s,name=n.replace(' ','_'))
if not MOD:
    cq.exporters.export(body,OUT+'/gehaeuse.step'); cq.exporters.export(lid,OUT+'/deckel.step'); asm.export(OUT+'/box_komplett.step')
    mitpf=cq.Workplane(cq.Compound.makeCompound([body.val()]+[parts[f'Abstandshalter {i}'].val() for i in (1,2,3,4)]))   # STL nur zum Ansehen und Pruefen
    cq.exporters.export(mitpf,OUT+'/gehaeuse.stl',tolerance=.05); cq.exporters.export(lid,OUT+'/deckel.stl',tolerance=.05)
    os.makedirs(OUT+'/teile',exist_ok=True)
    for n,s in parts.items(): cq.exporters.export(s,f"{OUT}/teile/{n.replace(' ','_')}.stl",tolerance=.05,angularTolerance=.2)
if __name__=='__main__': sys.exit(bool(hits))
