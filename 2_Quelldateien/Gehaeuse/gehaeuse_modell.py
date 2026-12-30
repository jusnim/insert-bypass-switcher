"""3D-Modell der Box in mm mit Kollisionspruefung.   (braucht cadquery)
python gehaeuse_modell.py platine.json ausgabeordner [--wie-gezeichnet] [--modelle=ordner]
--modelle: Originalmodelle der Hersteller aus modelle_laden.sh statt vereinfachter Koerper
x: links->rechts, y: Front->Rueckseite, z: unten->oben. Masse aus den Herstellerzeichnungen, siehe TEILE."""
import sys,json,itertools,os
import cadquery as cq
D=json.load(open(sys.argv[1])); OUT=sys.argv[2]; OLD='--wie-gezeichnet' in sys.argv; os.makedirs(OUT,exist_ok=True)
MOD=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--modelle=')),None)
CW,CH,CD=60,70,68; T=2.0        # Aussenmasse, Blech 5052 2 mm
GAP=8.7 if OLD else 10.0; PCB=1.6 # Abstandshalter, Platine
DR=next((float(a.split('=')[1]) for a in sys.argv if a.startswith('--toleranz=')),0)   # so viel mm groesser oder kleiner fertigt der Hersteller (Durchmesser, Spalt)
LB,LH,LK,LF=(12.25+DR/2,2.9+DR/2,5.75+DR/2,.3+DR/2)   # Lochradien: Kombi- und XLR-Buchsen, Schalterhebel (schraeg 2,63), Klinke; Luft zwischen Gehaeuse und Deckel
TOPY=39.1                       # Mitte Kombibuchsen ab Front
XLRY=31.9; JACKY=55.0 if OLD else 57.5
XS=(15.9,43.9) if OLD else (16,44); M=-1 if OLD else 1   # M=-1: Schraubloecher gespiegelt wie im Bild
B=lambda x0,x1,y0,y1,z0,z1:cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
Cz=lambda x,y,z0,z1,r:cq.Workplane('XY').center(x,y).circle(r).extrude(z1-z0).translate((0,0,z0))
Cy=lambda x,z,y0,y1,r:cq.Workplane('XZ').center(x,z).circle(r).extrude(-(y1-y0)).translate((0,y0,0))
PX=lambda x:3+x; PZ=lambda y:CH-3-y; Y0=T+GAP; Y1=Y0+PCB     # Platinenkoordinaten -> Box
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
pcb=B(PX(0),PX(54),Y0,Y1,PZ(64),PZ(0))
for h in D['holes']: pcb=pcb.cut(Cy(PX(h[0]),PZ(h[1]),Y0-1,Y1+1,1.45))
parts['Platine']=pcb
HT={'C':8.0,'D':2.4,'R':.7}
def fbox(ref,w,h,t): x,y=D['pos'][ref][:2]; return B(PX(x)-w/2,PX(x)+w/2,Y0-t,Y0,PZ(y)-h/2,PZ(y)+h/2)
for ref,(x,y,rot,kind) in D['pos'].items():
    r=round(rot)%180==90
    if MOD and kind: orig(ref,kind if kind!='1206' else ref[0],(PX(x),Y0,PZ(y)),(1,0,0),90,rot); continue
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
    for a,b in D['pads'][ref]: q=d(B(-.15,.15,Y0-.4,Y0+3.3,-.3,.3).translate((X,0,Z))).translate((PX(a)-X,0,PZ(b)-Z)); fuss=q if fuss is None else fuss.union(q)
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
def combo(X):                                 # Neutrik NCJ6FI-S, von innen montiert, Verriegelung nach hinten
    if MOD: return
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
def jack(X):                                  # nur fuer --wie-gezeichnet: Neutrik NMJ6HCD2 mit Metallring
    y,d=JACKY,(1 if OLD else -1); lo,hi=sorted((y+8.14*d,y-7.53*d))
    s=B(X-9.1,X+9.1,lo,hi,T,T+20.61).union(Cz(X,y,T+20.61,T+23.5,5.5)).union(Cz(X,y,-1.2,T,5.6)).union(Cz(X,y,-1.2-3.74,0,7.85).cut(Cz(X,y,-9,1,3.2)))
    for sx in (-8.115,8.115):
        for k in (4,10.35,16.7): a,b=sorted((y+8.14*d,y+12.14*d)); s=s.union(B(X+sx-.4,X+sx+.4,a,b,T+k-.6,T+k+.6))
    return s
for n,X in zip(('INPUT','RETURN'),XS):
    if MOD: orig('Buchse '+n,'combo',(X,TOPY,zi))
    else: parts['Buchse '+n]=combo(X)
def mutter(X):                                # Kunststoffmutter der NMJ6HFD2: Schluesselweite 15, 4,75 hoch, sitzt auf der 1,2-mm-Scheibe
    k=cq.Workplane('XY').polygon(6,15/cos(pi/6)).extrude(4.75).intersect(cq.Workplane('XY').circle(8.4).extrude(4.75).faces('<Z').chamfer(.6)).union(Cz(0,0,3.65,4.75,8.73))
    return k.cut(Cz(0,0,-1,6,5.56)).translate((X,JACKY,-5.95))
def jack_k(X):                                # Neutrik NMJ6HFD2: wie jack, aber Gewindenase aus Kunststoff statt Metallring
    y=JACKY; s=B(X-9.1,X+9.1,y-8.29,y+7.55,T,T+21).union(Cz(X,y,T+21,T+24,5.5)).union(Cz(X,y,T-7.4,T,5.55)).union(Cz(X,y,T-8.85,T-7.4,4.45)).cut(Cz(X,y,T-9,T+20,3.27))
    for sx in (-8.115,8.115):
        for k in (4.35,10.7,17.05): s=s.union(B(X+sx-.4,X+sx+.4,y-12.24,y-8.2,T+k-.6,T+k+.6))
    return s
def jack_o(X):                                # Originalmodell; die Mutter ist dort mit dem Gewinde verschmolzen und wird abgeschnitten
    q=[cq.Workplane(o) for o in cq.importers.importStep(f'{MOD}/klinke.step').solids().vals()]; Cx=lambda a,b,r:cq.Workplane('YZ').circle(r).extrude(b-a).translate((a,0,0))
    q[0]=q[0].intersect(Cx(-30,0,20).union(Cx(-1,10,5.55))); return [(p.rotate((0,0,0),(0,1,0),90).translate((X,JACKY,T)),'silber' if i else 'schwarz') for i,p in enumerate(q)]
kreuz=lambda x,y,z:B(x-1.3,x+1.3,y-.3,y+.3,z-.9,z+.9).union(B(x-.3,x+.3,y-1.3,y+1.3,z-.9,z+.9))
for n,X in zip(('SEND','OUTPUT'),XS):
    
    if MOD:
        orig('XLR '+n,'xlr',(X,XLRY,-.1),(1,0,0),180); 
        put('Klinke '+n,*jack_o(X))
        put('Ring Klinke '+n,(mutter(X),'schwarz')); put('Scheibe Klinke '+n,(Cz(X,JACKY,-1.2,0,7.85).cut(Cz(X,JACKY,-2,1,5.75)),'gummi'))
        for i,a in enumerate((1,-1)):
            x,y=X-9.5*a,XLRY-12*a; put(f'Schraube XLR {n} {i+1}',(cq.Workplane('XY').circle(2.75).workplane(offset=1.3).circle(1.45).loft().translate((x,y,-1.55)).union(Cz(x,y,-.3,6.45,1.45)).cut(kreuz(x,y,-1.55)),'stahl'))   # Kopf 5,5 mm nach DIN 965, sitzt etwa 0,45 mm tief in der Senkung
    elif not OLD: parts['XLR '+n]=xlr(X); parts['Klinke '+n]=jack_k(X); parts['Ring Klinke '+n]=mutter(X).union(Cz(X,JACKY,-1.2,0,7.85).cut(Cz(X,JACKY,-2,1,5.75)))
    else: parts['XLR '+n]=xlr(X); parts['Klinke '+n]=jack(X)
    for i,a in enumerate((1,-1)): parts[f'Mutter XLR {n} {i+1}']=cq.Workplane('XY').polygon(6,6.35).extrude(2.4).translate((X-9.5*a*M,XLRY-12*a,T)).cut(Cz(X-9.5*a*M,XLRY-12*a,T-1,T+3,1.5)) if MOD else Cz(X-9.5*a*M,XLRY-12*a,T,T+2.4,3.1).union(Cz(X-9.5*a*M,XLRY-12*a,T+2.4,T+3.2,1.5))
    for i,a in enumerate((1,-1)):
        Q='INPUT' if n=='SEND' else 'RETURN'; parts[f'Schraube {Q} {i+1}']=Cz(X-10*a*M,TOPY+11.5*a,zi,CH+2,1.24).union(Cz(X-10*a*M,TOPY+11.5*a,CH,CH+2,2.75).faces('>Z').edges().chamfer(.5).cut(kreuz(X-10*a*M,TOPY+11.5*a,CH+2)))
# ---------------------------------------------------------------- GEHAEUSE
# Zwei Blechteile, innen Biegeradius RI: Gehaeuse = Front, Ober- und Unterseite; Deckel = Seiten und Rueckseite
RI=1.7; RA=RI+T; RL=1.5; SP=LF; GX0,GX1=T+SP,CW-T-SP; DZ0,DZ1=T+SP,CH-T-SP   # RL: Breite der Entlastungsschnitte neben den Laschen
def rohr(a,b,ax,sel):    # Kasten a..b mit gerundeten Kanten minus Innenraum: gebogenes Blech laengs der Achse ax
    q=B(a[0],b[0],a[1],b[1],a[2],b[2]).edges('|'+ax).edges(sel).fillet(RA); k={'X':(0,T,T),'Z':(T,T,0)}[ax]
    return q.cut(B(a[0]+k[0],b[0]-k[0],a[1]+k[1],b[1]-k[1],a[2]+k[2],b[2]-k[2]).edges('|'+ax).edges(sel).fillet(RI))
ZL,YL=(17.1,24.1),10.0        # Laschen links und rechts an der Front: Hoehe von bis, Tiefe
body=rohr((GX0,0,0),(GX1,CD+20,CH),'X','<Y').cut(B(-1,CW+1,CD,CD+30,-1,CH+1))
for x0,x1 in ((GX0-1,GX0+RA+.2),(GX1-RA-.2,GX1+1)): body=body.cut(B(x0,x1,-1,T+1,ZL[0]-RL,ZL[1]+RL))
body=body.union(rohr((GX0,0,ZL[0]),(GX1,YL+20,ZL[1]),'Z','<Y').cut(B(-1,CW+1,YL,YL+30,-1,CH+1)))
for ref,(X,Z) in SWP.items(): body=body.cut(Cy(X,Z,-1,T+1,LH))
body=body.cut(Cy(SX,SZ,-1,T+1,4.0+DR/2))
for X in XS:
    body=body.cut(Cz(X,TOPY,zi-1,CH+1,LB)).cut(Cz(X,XLRY,-1,T+1,LB)).cut(Cz(X,JACKY,-1,T+1,LK))
    for a in (1,-1): body=body.cut(Cz(X-10*a*M,TOPY+11.5*a,zi-1,CH+1,1.6)).cut(Cz(X-9.5*a*M,XLRY-12*a,-1,T+1,1.6))
for i,h in enumerate(D['holes']):         # Einpress-Abstandshalter M2,5 blind, buendig in der Front, 10 mm hoch ueber dem Blech
    X,Z=PX(h[0]),PZ(h[1]); body=body.cut(Cy(X,Z,-1,T+1,2.11))
    parts[f'Abstandshalter {i+1}']=Cy(X,Z,0,Y0,2.1).cut(Cy(X,Z,Y0-7,Y0+1,1.05))
    parts[f'Schraube Platine {i+1}']=Cy(X,Z,Y1,Y1+1.7,2.4).union(Cy(X,Z,Y0-3.4,Y1,1.0))
YH=61.5; XO=(5.2,54.8); XU=(26.5,33.5); LS=((8,CH),(52,CH),(30,0))   # Laschen des Deckels oben und unten, Schrauben (x, z) bei Tiefe YH
lid=rohr((0,-20,0),(CW,CD,CH),'Z','>Y').cut(B(-1,CW+1,-30,0,-1,CH+1)).intersect(B(0,CW,0,CD+9,0,CH).edges('|X').edges('<Y').fillet(RA))   # Seiten vorn gerundet wie die Biegung der Front
for z0,z1 in ((-1,DZ0),(DZ1,CH+1)): lid=lid.cut(B(-1,CW+1,CD-RA-.5,CD+1,z0,z1))
for (x0,x1),z0,z1 in ((XO,DZ1-RA-.2,CH+1),(XU,-1,DZ0+RA+.2)):
    lid=lid.cut(B(x0-RL,x1+RL,CD-T-1,CD+1,z0,z1)); lid=lid.union(rohr((x0,30,DZ0),(x1,CD,DZ1),'X','>Y').cut(B(-1,CW+1,20,CD-11,-1,CH+1)).cut(B(-1,CW+1,20,CD+1,*((-1,CH/2) if z1>CH else (CH/2,CH+1)))))
ZS=sum(ZL)/2; YS=6.5                      # Deckelschrauben links und rechts, vorn in die Laschen der Front; rechts zwischen C2 und C3, deshalb nur 5 mm lang
Cx=lambda x,a,b,r:cq.Workplane('YZ').center(x[0],x[1]).circle(r).extrude(b-a).translate((a,0,0))
def dschraube(n,q): parts['Schraube Deckel '+n]=q
for X0,s,n in ((0,-1,'links'),(CW,1,'rechts')):
    lid=lid.cut(Cx((YS,ZS),X0-3,X0+3,1.5+DR/2)); body=body.cut(Cx((YS,ZS),*sorted((X0-s*2.1,X0-s*7)),1.05))
    dschraube(n,Cx((YS,ZS),*sorted((X0,X0+s*1.6)),2.4).union(Cx((YS,ZS),*sorted((X0,X0-s*5)),1.04)).cut(kreuz(0,0,0).rotate((0,0,0),(0,1,0),90).translate((X0+s*1.6,YS,ZS))))
for (X,Z),n in zip(LS,('oben 1','oben 2','unten')):
    s=1 if Z else -1; body=body.cut(Cz(X,YH,Z-3,Z+3,1.5+DR/2)); lid=lid.cut(Cz(X,YH,*sorted((Z-s*2.1,Z-s*7)),1.05))
    dschraube(n,Cz(X,YH,*sorted((Z,Z+s*1.6)),2.4).union(Cz(X,YH,*sorted((Z,Z-s*5)),1.04)).cut(kreuz(X,YH,Z+s*1.6)))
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
    if any(x.startswith('Schraube XLR') for x in s) and any(x.startswith(('XLR','Mutter')) for x in s): return True
    return s=={'RV1','Knopf'} or any(x.startswith('Schraube '+n) and y=='Buchse '+n for n in('INPUT','RETURN') for x,y in((a,b),(b,a)))
for a,b in itertools.combinations(parts,2):
    if ok(a,b) or not near(bb[a],bb[b],1.0): continue
    v=parts[a].intersect(parts[b]).vals(); vol=sum(q.Volume() for q in v)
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
print('Hebel steht vor der Front: %.1f mm, Potiachse: %.1f mm'%(18-GAP-T,20-GAP-T))
for a,b in [('Platine',f'Abstandshalter {i}') for i in (1,2,3,4)]+[(f'Abstandshalter {i}','Gehaeuse') for i in (1,2,3,4)]+[(n,'Gehaeuse') for n in parts if n.startswith(('Buchse','XLR','Klinke'))]:   # Sitz: liegt auf
    d=parts[a].val().distance(parts[b].val()); assert d<.02 or OLD,f'{a} liegt nicht auf: {d:.2f} mm'
v=sum(q.Volume() for q in kn.intersect(parts['RV1']).vals()); assert v<.01,f'Knopf klemmt auf der Achse: {v:.2f} mm3'
print('Knopf auf der Achse: %.1f mm tief'%(KU-(SH-12.5)))
print('Sitz: Platine und alle Buchsen liegen auf')
d=body.val().distance(lid.val()); print('Spalt Deckel -> Gehaeuse: %.2f mm'%d); assert OLD or abs(d-SP)<.02,'Spalt zwischen Deckel und Gehaeuse stimmt nicht'
for q in (body,lid): assert len(q.solids().vals())==1 and q.val().isValid(),'Blechteil haengt nicht zusammen'
assert all(parts['Gehaeuse'].val().distance(parts[r].val())>.3 for r in SWP),'Schalter streift das Gehaeuse'
# Montage: Platine und Buchsen muessen durch die offene Rueckseite passen
print('Platine passt durch die Rueckseite:',54<CW-2*T and 64<CH-2*T)
asm=cq.Assembly()
for n,s in parts.items(): asm.add(s,name=n.replace(' ','_'))
if not OLD and not MOD:
    cq.exporters.export(body,OUT+'/gehaeuse.step'); cq.exporters.export(lid,OUT+'/deckel.step'); asm.export(OUT+'/box_komplett.step')
    mitpf=cq.Workplane(cq.Compound.makeCompound([body.val()]+[parts[f'Abstandshalter {i}'].val() for i in (1,2,3,4)]))   # STL nur zum Ansehen und Pruefen
    cq.exporters.export(mitpf,OUT+'/gehaeuse.stl',tolerance=.05); cq.exporters.export(lid,OUT+'/deckel.stl',tolerance=.05)
    os.makedirs(OUT+'/teile',exist_ok=True)
    for n,s in parts.items(): cq.exporters.export(s,f"{OUT}/teile/{n.replace(' ','_')}.stl",tolerance=.05,angularTolerance=.2)
if __name__=='__main__': sys.exit(bool(hits) and not OLD)
