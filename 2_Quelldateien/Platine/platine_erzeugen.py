"""Erzeugt die beiden Platinen von V23:   python3 platine_erzeugen.py schalter|buchsen [--suche [runden]]
schalter: Schalter, Poti und Schaltung, hinter der Front.   buchsen: alle sechs Buchsen und der Brummschutz, dahinter.
Zwei Folienkabel (16 Adern, je zwei pro Leitung) verbinden J1 mit J1 (links) und J2 mit J2 (rechts), von vorn gesehen."""
import pcbnew as p, math, multiprocessing, sys
WAS=sys.argv[1] if len(sys.argv)>1 else ''
if WAS not in ('schalter','buchsen'): sys.exit(__doc__)
SCH=WAS=='schalter'; NAME=WAS+'platine_v23'
from pcbnew import VECTOR2I, FromMM as mm
L='/usr/share/kicad/footprints/'
b=p.NewBoard(NAME+'.kicad_pcb'); OX,OY=100,60
SX=18 if SCH else 0   # while parts are placed: the front pattern starts 18 mm right of the board edge
def V(x,y): return VECTOR2I(mm(x+SX+OX),mm(y+OY))
nets={}
def net(n):
    if n not in nets:
        N=p.NETINFO_ITEM(b,n); b.Add(N); nets[n]=N
    return nets[n]
F,B=p.F_Cu,p.B_Cu
ds=b.GetDesignSettings(); ds.m_TrackMinWidth=mm(.2); ds.m_CopperEdgeClearance=mm(.4)
def silk(par,t,x,y,s=1.0,layer=p.F_SilkS,just=None):
    q=p.PCB_TEXT(b); q.SetText(t); q.SetPosition(V(x,y)); q.SetLayer(layer)
    q.SetTextSize(VECTOR2I(mm(s),mm(s))); q.SetTextThickness(mm(.15 if s<1.4 else .22))
    if layer==p.B_SilkS: q.SetMirrored(True)
    b.Add(q)
def fp(ref,val,x,y):
    f=p.FOOTPRINT(b); f.SetPosition(V(x,y)); f.SetReference(ref); f.SetValue(val)
    f.SetAttributes(p.FP_THROUGH_HOLE); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    f.SetFPID(p.LIB_ID('ab',ref+'_custom')); b.Add(f); return f
def pad(f,num,x,y,sx,sy,dx,dy,n,shape=p.PAD_SHAPE_OVAL):
    q=p.PAD(f); q.SetNumber(num); q.SetAttribute(p.PAD_ATTRIB_PTH); q.SetLayerSet(p.PAD.PTHMask())
    q.SetShape(shape); q.SetSize(VECTOR2I(mm(sx),mm(sy)))
    q.SetDrillShape(p.PAD_DRILL_SHAPE_CIRCLE if dx==dy else p.PAD_DRILL_SHAPE_OBLONG)
    q.SetDrillSize(VECTOR2I(mm(dx),mm(dy))); f.Add(q); q.SetPosition(V(x,y)); 
    try: q.SetPos0(q.GetPosition()-f.GetPosition())
    except Exception: pass
    if n: q.SetNet(net(n))
    return q
def rect(x1,y1,x2,y2,layer=p.F_SilkS,w=.15):
    s=p.PCB_SHAPE(b,p.SHAPE_T_RECT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
def line(x1,y1,x2,y2,layer=p.F_SilkS,w=.15):
    s=p.PCB_SHAPE(b,p.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
def circ(x,y,r,layer=p.F_SilkS,w=.15):
    s=p.PCB_SHAPE(b,p.SHAPE_T_CIRCLE); s.SetCenter(V(x,y)); s.SetEnd(V(x+r,y)); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)

import heapq,random,math
# enclosure (mm) drives the boards. The front pattern is 60 wide and sits in the middle of the 96 mm wide box
CW,CH=60,70; M=3; W,H=90,CH-2*M
def E(x,y): return (x-M,y-M)
BLOCK=[]   # areas without copper: slots and cut corners (x1,y1,x2,y2) in board coordinates
def outline(ecke=None):
    """ecke: width and height cut off at both upper corners, where the tabs for the lid screws are"""
    a,c=ecke or (0,0); P=[(0,c),(a,c),(a,0),(W-a,0),(W-a,c),(W,c),(W,H),(0,H)] if ecke else [(0,0),(W,0),(W,H),(0,H)]
    if ecke: BLOCK.extend([(0,0,a,c),(W-a,0,W,c)])
    for u,v in zip(P,P[1:]+P[:1]): line(u[0]-SX,u[1],v[0]-SX,v[1],p.Edge_Cuts,.1)
def slot(x1,y1,x2,y2): rect(x1-SX,y1,x2-SX,y2,p.Edge_Cuts,.1); BLOCK.append((x1,y1,x2,y2))
STUB=[]     # (net, x, y): end of the short track that joins the two pads of one line
def ffc(ref,x,y,auf,ns,t):
    """Hirose FH12-16S, opening upwards or downwards. ns: 8 nets from left to right as seen on this side, two wires each"""
    f=p.FootprintLoad(L+'Connector_FFC-FPC.pretty','Hirose_FH12-16S-0.5SH_1x16-1MP_P0.50mm_Horizontal'); f.SetReference(ref); f.SetValue('FH12-16S-0.5SH(55)'); b.Add(f)
    f.SetPosition(V(x-SX,y)); f.SetOrientationDegrees(180 if auf else 0); f.Value().SetVisible(False); f.Reference().SetVisible(False); d=1 if auf else -1
    P=sorted((q for q in f.Pads() if q.GetNumber()!='MP'),key=lambda q:q.GetPosition().x)
    for k,n in enumerate(ns):
        if not n: continue
        for q in P[2*k:2*k+2]: q.SetNet(net(n))
        xs=[p.ToMM(q.GetPosition().x)-OX for q in P[2*k:2*k+2]]; ym=y+1.85*d; ye=round((ym+1.4*d)/.25)*.25; xm=round(sum(xs)/2/.25)*.25
        for u in xs: STUB.append((n,u,ym,u,ym+.9*d,.25))
        STUB.append((n,xs[0],ym+.9*d,xs[1],ym+.9*d,.25)); STUB.append((n,sum(xs)/2,ym+.9*d,xm,ye,.4))
    for q in f.Pads():
        if q.GetNumber()=='MP': q.SetNet(net('GND'))
    silk(b,ref+' '+t,x-SX,y+(-1.2 if auf else 1.6),.8)
LINKS=['GND','INR2','INR3','GND','LOOP_GND','SNJ2','SNJ3','LOOP_GND']; RECHTS=['LOOP_GND','RTN2','RTN3','LOOP_GND','GND','OUJ2','OUJ3','GND']   # left to right seen from the front
KX,KY,KS1,KS2=8,22.75,6.1,7.9   # flat cables: middle from the board edge, middle of the connector, slot. The end of the cable is stiff for up to 10 mm and goes in straight, so the slot is 10 mm away from the opening
def kabel(links,rechts):
    """both boards have connectors and slots at the same places, one behind the other"""
    for ref,x,ns,t in (('J1',KX if SCH else W-KX,links,'LEFT'),('J2',W-KX if SCH else KX,rechts,'RIGHT')): slot(x-4.9,KS1,x+4.9,KS2); ffc(ref,x,KY,True,ns,t)
GOLD='ATE2D-2M3-10-Z'   # Nidec, DPDT ON-ON, gold contacts, pins 2.54 x 2.54, holes 1.0 (datasheet page 10), body 5 x 9.5; closed contact lies opposite to the lever
def dpdt(ref,X,Y,n,typ=GOLD):
    f=fp(ref,typ,X,Y)
    for k,x,y in (('3',-1.27,-2.54),('2',-1.27,0),('1',-1.27,2.54),('6',1.27,-2.54),('5',1.27,0),('4',1.27,2.54)): pad(f,k,X+x,Y+y,1.6,1.6,1,1,n[k])
    rect(X-2.6,Y-4.85,X+2.6,Y+4.85)
D2=lambda *a: dict(zip('123456',a))
if SCH:
    outline((10,3)); kabel(LINKS,['']+RECHTS[1:3]+['']+RECHTS[4:])   # J2: the RETURN shield is joined on the other board only
    x,y=E(9.5,21); dpdt('SW5',x,y,D2('INR2','IN2','PI2','INR3','IN3','PI3')); silk(b,'SW5 INPUT',x+3,y-6.8,.8); silk(b,'0 dB',x+4.7,y-3,.8); silk(b,'-34 dB',x+5.3,y+3,.8); silk(b,'LINE > MIC',x,y+6.4,.8); 
    x,y=E(50.5,21); dpdt('SW4',x,y,D2('RTN2','A2','B2','RTN3','A3','B3')); silk(b,'SW4 COARSE',x-3.7,y-6.8,.8); silk(b,'0 dB',x-4.7,y-3,.8); silk(b,'-20 dB',x-5.3,y+3,.8); silk(b,'PEDALS',x,y+6.4,.8)
    # SW1 lies on its side: lever left = INPUT, so the INPUT contacts are on the right
    x,y=E(39,49); f=fp('SW1',GOLD,x,y)
    for k,px,py,t in (('3',-1.27,-2.54,'RO2'),('2',-1.27,0,'OUT2'),('1',-1.27,2.54,'IN2'),('6',1.27,-2.54,'RO3'),('5',1.27,0,'OUT3'),('4',1.27,2.54,'IN3')): pad(f,k,x+py,y-px,1.6,1.6,1,1,t)
    rect(x-4.85,y-2.6,x+4.85,y+2.6); silk(b,'SW1',x,y+3.7,.8); silk(b,'DRY',x-3,y-3.7,.8); silk(b,'WET',x+3,y-3.7,.8)
    # SW3: lever up = ON
    x,y=E(12,59.5); f=fp('SW3',GOLD,x,y)
    for k,px,py,t in (('3',-1.27,-2.54,'LOOP_GND'),('2',-1.27,0,'SND2'),('1',-1.27,2.54,'IN2'),('6',1.27,-2.54,'LOOP_GND'),('5',1.27,0,'SND3'),('4',1.27,2.54,'IN3')): pad(f,k,x+px,y+py,1.6,1.6,1,1,t)
    rect(x-2.6,y-4.85,x+2.6,y+4.85); silk(b,'SW3 SEND',x,y-5.8,.8); silk(b,'ON',x+4.1,y-3,.8); silk(b,'OFF',x+4.4,y+3,.8)
    # FINE: CTR R09542N0 (single 10k log, shoulder 7.5, shaft 12.5) across pin 2 and 3. Drawing seen from the shaft side: pins below the shaft, 1 = left end, 2 = wiper, 3 = right end
    x,y=E(36,21); f=fp('RV1','10k log (R09542N0-FB12.5A7.0-A103-005)',x,y)
    for k,dx,n in (('1',-2.5,'RO3'),('2',0,'RO2'),('3',2.5,'RO2')):   # 3 joins the wiper: a bad wiper contact leaves 10k instead of an open circuit
        pad(f,k,x+dx,y+7.5,1.6,1.6,1.1,1.1,n,p.PAD_SHAPE_RECT if k=='1' else p.PAD_SHAPE_CIRCLE)
    for d in (-4.75,4.75): pad(f,'MP',x+d,y,3.2,2.5,2.4,1.2,'GND')   # slot twice as long as wide, as JLCPCB asks
    line(x-4.75,y-4.85,x+4.75,y-4.85); line(x-4.75,y+6.5,x+4.75,y+6.5)
    for u in (-4.75,4.75): line(x+u,y-4.85,x+u,y-1.6); line(x+u,y+1.6,x+u,y+6.5)
    circ(x,y,2.4); silk(b,'RV1',x,y,.8); silk(b,'10k LOG',x-.5,y-6.7,.8); silk(b,'-37 dB',x-7.6,y+5.2,.8); silk(b,'-3 dB',x+7.3,y+5.2,.8)
def lib(l,n,ref,val,x,y,rot,ns):
    f=p.FootprintLoad(L+l+'.pretty',n); f.SetReference(ref); f.SetValue(val); b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot)
    f.Value().SetVisible(False); f.Reference().SetVisible(False)
    for q in f.Pads():
        if q.GetNumber() in ns: q.SetNet(net(ns[q.GetNumber()]))
    return f

if SCH:
    R='R_1206_3216Metric_Pad1.30x1.75mm_HandSolder'; A='Resistor_SMD'
    YR=31.2
    for ref,v,X,n1,n2 in (('R7','4k7',3.4,'INR2','PI2'),('R8','4k7',7,'INR3','PI3'),('R9','220R',10.6,'PI2','PI3'),('R19','300R',37.9,'A3','RO3'),
                          ('R1','10k',42,'RTN2','B2'),('R2','10k',48,'RTN3','B3')):
        lib(A,R,ref,v,X,YR,-90,{'1':n1,'2':n2}); silk(b,ref,X,YR-3.3,.8)
    lib(A,R,'R18','300R',33,32.2,-90,{'1':'A2','2':'RO2'}); silk(b,'R18',35.1,32.2,.8)   # R18 and R19 let the shunt pot work
    D='D_SMA'
    # phantom blocking: + towards OUTPUT / SEND jack, bleeders hold the inner side at 0 V
    for ref,X,Y,rot,a,c in (('C2',48.1,42.5,0,'OUJ2','OC2'),('C3',48.1,50.2,0,'OUJ3','OC3'),('C4',17.4,38.2,90,'SNJ2','SC2'),('C5',25.1,38.2,90,'SNJ3','SC3')):
        lib('Capacitor_SMD','CP_Elec_6.3x7.7',ref,'22u 63V',X,Y,rot,{'1':a,'2':c}); silk(b,ref,X,Y,.8)
    for ref,v,X,Y,a,c in (('R10','22k',35.8,57.4,'OUT2','GND'),('R11','22k',38.4,57.4,'OUT3','GND'),('R12','22k',4.6,46,'IN2','GND'),('R13','22k',8.2,46,'IN3','GND')):
        lib(A,R,ref,v,X,Y,-90,{'1':a,'2':c}); silk(b,ref,X,{5:1.7,57.4:60.8,46:42.7}[Y],.8)
    # 48 V discharge protection: 10R limits the current out of C2-C5, the TVS clamps the inner side
    for ref,X,Y,a,c in (('R14',45,37.6,'OC2','OUT2'),('R15',49.4,55.3,'OC3','OUT3'),('R16',17.4,31.4,'SC2','SND2'),('R17',25.1,31.4,'SC3','SND3')):
        lib(A,R,ref,'10R',X,Y,0,{'1':a,'2':c})
    for ref,X,Y,rot,a,c in (('D5',42.1,44.6,90,'OUT2','GND'),('D6',42.4,54.4,0,'OUT3','GND'),('D7',16.6,46.2,0,'SND2','LOOP_GND'),('D8',24.6,46.2,0,'SND3','LOOP_GND')):
        f=lib('Diode_SMD','D_SOD-123F',ref,'SMF15CA',X,Y,rot,{'1':a,'2':c})
        for q in f.Pads():   # land pattern of the SMF15CA datasheet: 1.2 x 1.2, 3.2 apart (KiCad: 1.1 and 2.8)
            q.SetSize(VECTOR2I(mm(1.2),mm(1.2))); u,w=(1.6 if q.GetNumber()=='2' else -1.6),math.radians(rot); q.SetPosition(V(X+u*math.cos(w),Y-u*math.sin(w))); q.SetPos0(VECTOR2I(mm(u),0))
        for g in f.GraphicalItems():   # outline clear of the longer pads
            if g.GetLayer()==p.F_SilkS and g.GetClass()!='MTEXT':
                for ge,se in ((g.GetStart0,g.SetStart0),(g.GetEnd0,g.SetEnd0)):
                    if p.ToMM(ge().x)<-2: se(VECTOR2I(mm(-2.45),ge().y))
                g.SetDrawCoord()
    for t,X,Y in (('R14',45,35.9),('R15',46,55.3),('R16',17.4,29.6),('R17',25.1,29.6),('D5',42.1,47.7),('D6',42.4,56.1),('D7',16.6,48),('D8',24.6,48)): silk(b,t,X,Y,.8)
    silk(b,'INSERT BYPASS SWITCHER',27,30.2,1.3,p.B_SilkS); silk(b,'V23 SCHALTER',27,32.3,1.3,p.B_SilkS); silk(b,'MIC / LINE LEVEL ONLY',27,34.6,1.0,p.B_SilkS); silk(b,'NO POWER AMP OUTPUTS - NO 48V',27,37.1,1.0,p.B_SilkS); silk(b,'1=GND 2=HOT(+) 3=COLD(-)',27,38.9,1.0,p.B_SilkS)
    MH=[(3.4,9.6),(50.6,9.6),(3.4,38),(50.6,36.2)]
    # H1 joins GND and the metal case through its bare ring, the other three stay insulated
    pad(fp('H1','M2.5 CHASSIS',*MH[0]),'1',*MH[0],5,5,2.9,2.9,'GND',p.PAD_SHAPE_CIRCLE); silk(b,'CHASSIS',MH[0][0]+6.2,MH[0][1],.8,p.B_SilkS)
    for i,(hx,hy) in list(enumerate(MH))[1:]:
        f=fp('H%d'%(i+1),'M2.5',hx,hy); q=p.PAD(f); q.SetNumber(''); q.SetAttribute(p.PAD_ATTRIB_NPTH); q.SetLayerSet(p.PAD.PTHMask())
        q.SetShape(p.PAD_SHAPE_CIRCLE); q.SetSize(VECTOR2I(mm(2.9),mm(2.9))); q.SetDrillSize(VECTOR2I(mm(2.9),mm(2.9))); f.Add(q); q.SetPosition(V(hx,hy)); circ(hx,hy,2.4)
        z=p.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(p.LSET.AllCuMask(2)); o=z.Outline(); o.NewOutline()
        for k in range(24): o.Append(V(hx+3*math.cos(k*math.pi/12),hy+3*math.sin(k*math.pi/12)))   # 5 mm hex spacer
        b.Add(z)

XI,XR,XS,XO,KS,KO=61,29,57.9,32.1,80.2,9.8   # middle of INPUT, RETURN, XLR SEND, OUTPUT, jack SEND, OUTPUT, seen from the back (= component side)
def buchse(ref,val,lb,x,y,rot,ns):
    f=lib('Connector_Audio',lb,ref,val,x,y,rot,ns)
    for g in f.GraphicalItems():   # the outlines reach over the board edge; einbau_testen.py checks the real bodies in 3D
        if g.GetLayer() in (p.F_SilkS,p.B_SilkS,p.F_CrtYd,p.B_CrtYd): g.SetLayer(p.Dwgs_User)
    for q in f.Pads():
        if q.GetAttribute()==p.PAD_ATTRIB_NPTH: q.SetLocalClearance(mm(.3))
        elif val[:3]=='NMJ': q.SetSize(VECTOR2I(mm(2.35),mm(2.35)))
    return f
if not SCH:
    # G touches the metal case: joined to GND at INPUT and OUTPUT, open at SEND and RETURN, whose ground must stay off the case
    outline(); kabel(LINKS[::-1],RECHTS[::-1])
    for ref,x,g,n in (('J3',XI,'GND','INR'),('J4',XR,'LOOP_GND','RTN')): buchse(ref,'NCJ6FI-H','Jack_XLR-6.35mm_Neutrik_NCJ6FI-H_Horizontal',x-6.1,17.4,90,{**({'G':g} if g=='GND' else {}),'1':g,'2':n+'2','3':n+'3','S':g,'T':n+'2','R':n+'3'})
    for ref,x,g,n in (('J5',XS,'LOOP_GND','SNJ'),('J6',XO,'GND','OUJ')): buchse(ref,'NC3MAH','Jack_XLR_Neutrik_NC3MAH_Horizontal',x-3.81,47.22,0,{**({'G':g} if g=='GND' else {}),'1':g,'2':n+'2','3':n+'3'})
    for ref,x,g,n in (('J7',KS,'LOOP_GND','SNJ'),('J8',KO,'GND','OUJ')): buchse(ref,'NMJ6HFD2-AU','Jack_6.35mm_Neutrik_NMJ6HFD2-AU_Horizontal',x+8.115,47.95,270,{'S':g,'T':n+'2','R':n+'3'})
    R='R_1206_3216Metric_Pad1.30x1.75mm_HandSolder'; A='Resistor_SMD'; D='D_SMA'
    # ground loop breaker, next to the jacks: fault current between the grounds does not pass the flat cables
    lib('Diode_SMD',D,'D1','S3MA',59,29,0,{'1':'GLB_A','2':'LOOP_GND'}); lib('Diode_SMD',D,'D2','S3MA',59,34,180,{'2':'GLB_A','1':'GND'})
    lib('Diode_SMD',D,'D3','S3MA',69,29,0,{'1':'GLB_B','2':'GND'}); lib('Diode_SMD',D,'D4','S3MA',69,34,180,{'2':'GLB_B','1':'LOOP_GND'})
    lib(A,R,'R4','100R',59,38.5,0,{'1':'GND','2':'LOOP_GND'}); lib('Capacitor_SMD','C_1206_3216Metric_Pad1.33x1.80mm_HandSolder','C1','10n',69,38.5,0,{'1':'GND','2':'LOOP_GND'})
    lib('Jumper','SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm','JP1','OPEN',79,34,0,{'1':'GND','2':'LOOP_GND'})
    for t,X,Y in (('D1',59,26.8),('D2',59,31.6),('D3',69,26.8),('D4',69,31.6),('R4',59,40.4),('C1',69,40.4),('JP1 GND',79,32.2)): silk(b,t,X,Y,.8)
    for t,X,Y in (('INPUT',XI,1.5),('RETURN',XR,1.5),('SEND',XS,62.5),('OUTPUT',XO,62.5),('SEND',KS,62.5),('OUTPUT',KO,62.5)): silk(b,t,X,Y,1.0); silk(b,t,X,Y,1.0,p.B_SilkS)
    silk(b,'INSERT BYPASS SWITCHER',18,30,1.3); silk(b,'V23 BUCHSEN',18,32.4,1.3); silk(b,'MIC / LINE LEVEL ONLY',18,35,1.0); silk(b,'NO POWER AMP OUTPUTS - NO 48V',18,37.2,1.0)
for f in b.GetFootprints():
    if f.GetReference() in ('J1','J2'):   # pads too narrow for thermal spokes
        for q in f.Pads(): q.SetZoneConnection(p.ZONE_CONNECTION_FULL)
# diodes carry the fault current between the grounds: solid copper instead of thermal spokes
for f in b.GetFootprints():
    if f.GetReference() in ('D1','D2','D3','D4'):
        for q in f.Pads(): q.SetZoneConnection(p.ZONE_CONNECTION_FULL)
SX=0   # from here on everything is in board coordinates
# printed text, so that no via lands in it
texts=[]
for q in b.GetDrawings():
    if q.GetClass()=='PCB_TEXT':
        bb=q.GetBoundingBox(); texts.append((p.ToMM(bb.GetLeft())-OX,p.ToMM(bb.GetTop())-OY,p.ToMM(bb.GetRight())-OX,p.ToMM(bb.GetBottom())-OY))
def in_text(x,y,r=.4): return any(x1-r<x<x2+r and y1-r<y<y2+r for x1,y1,x2,y2 in texts)
# --- grid autorouter, 2 layers ---
G=.25; NX,NY=int(W/G)+1,int(H/G)+1; CL=.3
# (track width, via diameter, via drill): the ground path through the diodes is wide, audio is thin
AUDIO,FAULT=(.4,.8,.4),(1.2,1.2,.6)
cls=lambda n: FAULT if n in ('GLB_A','GLB_B') or (n=='LOOP_GND' and not SCH) else AUDIO   # LOOP_GND~: thin tail from the wide copper to the flat cables
base=lambda n:n.rstrip('~')
BACK=1.6   # a track on B.Cu costs this much more than on F.Cu: keeps the ground plane whole
VIA={AUDIO:18,FAULT:60}
# no signal via under the metal switch housings (only solder mask would insulate it)
bodies=[(p.ToMM(f.GetPosition().x)-OX,p.ToMM(f.GetPosition().y)-OY,*{'SW1':(4.75,2.5),'RV1':(4.6,4.1)}.get(f.GetReference(),(2.5,4.75))) for f in b.GetFootprints() if f.GetReference().startswith('SW') or f.GetReference()=='RV1']
def under(x,y): return any(abs(x-u)<w+.6 and abs(y-v)<h+.6 for u,v,w,h in bodies)
tvia={(i,j) for i in range(NX) for j in range(NY) if in_text(i*G,j*G) or under(i*G,j*G)}
pads=[]; stubs=[]   # stubs: copper that only blocks, already joined
for f in b.GetFootprints():
    for q in f.Pads():
        c=q.GetPosition(); bb=q.GetBoundingBox(); hw,hh=p.ToMM(bb.GetWidth())/2,p.ToMM(bb.GetHeight())/2
        th=q.GetAttribute()==p.PAD_ATTRIB_PTH
        if q.GetAttribute()==p.PAD_ATTRIB_NPTH: pads.append(('#H',p.ToMM(c.x)-OX,p.ToMM(c.y)-OY,2.8,2.8,(0,1))); continue
        (stubs if f.GetReference() in ('J1','J2') else pads).append((q.GetNetname() or '#P',p.ToMM(c.x)-OX,p.ToMM(c.y)-OY,hw,hh,(0,1) if th else (0,)))
for x1,y1,x2,y2 in BLOCK: pads.append(('#S',(x1+x2)/2,(y1+y2)/2,(x2-x1)/2+.2,(y2-y1)/2+.2,(0,1)))
for q in pads[:]:   # room for the thermal spokes of the pot's lugs
    if q[0]=='GND' and q[3]>q[4]>1.2 and q[5]==(0,1): pads.append(('#S',q[1],q[2],q[3]+.6,q[4]+.6,(0,1)))
GEND=[]
for n,x1,y1,x2,y2,w in STUB:
    stubs.append((n,(x1+x2)/2,(y1+y2)/2,abs(x1-x2)/2+w/2,abs(y1-y2)/2+w/2,(0,)))
    if w==.4: GEND.append((x2,y2,x2,y2+(.75 if y2>y1 else -.75))) if n=='GND' else pads.append((n+('~' if n=='LOOP_GND' and not SCH else ''),x2,y2,.2,.2,(0,)))
# keep room for the ground vias in crowded spots before routing (pad x, y, via x, y)
TIES={'FFC':GEND}
for x1,y1,x2,y2 in sum(TIES.values(),[]): pads.append(('GND',(x1+x2)/2,(y1+y2)/2,abs(x1-x2)/2+.4,abs(y1-y2)/2+.4,(0,1)))
def route(order):
    owns={c:[{},{}] for c in (AUDIO,FAULT)}  # cell -> nets that block, per width of the track being routed
    viabs={c:{} for c in (AUDIO,FAULT)}
    def block(net,x,y,hw,hh,layers):
        for r,store,viab in [(CL+c[0]/2,owns[c],None) for c in owns]+[(CL+c[1]/2,None,viabs[c]) for c in viabs]:
            for i in range(max(0,int((x-hw-r)/G)),min(NX,int((x+hw+r)/G)+2)):
                for j in range(max(0,int((y-hh-r)/G)),min(NY,int((y+hh+r)/G)+2)):
                    dx=max(0,abs(i*G-x)-hw); dy=max(0,abs(j*G-y)-hh)
                    if dx*dx+dy*dy<(r-.001)**2:
                        if store is None: viab.setdefault((i,j),set()).add(net)
                        else:
                            for l in layers: store[l].setdefault((i,j),set()).add(net)
    for q in pads+stubs: block(base(q[0]),*q[1:])
    for q in pads+stubs:   # never drop a via into an SMD pad (solder would wick away)
        if q[5]==(0,):
            for i in range(int((q[1]-q[3]-.55)/G),int((q[1]+q[3]+.55)/G)+2):
                for j in range(int((q[2]-q[4]-.55)/G),int((q[2]+q[4]+.55)/G)+2):
                    for viab in viabs.values(): viab.setdefault((i,j),set()).add('#')
    out=[]; tot=0
    ed=int(.8/G)
    for n in order:
        C=cls(n); own=owns[C]; viab=viabs[C]; TW=C[0]
        P=[q for q in pads if q[0]==n]; cells=lambda q:[(int(round(q[1]/G)),int(round(q[2]/G)),l) for l in q[5]]
        n0=n; n=base(n); tree=set(cells(P[0])); rest=P[1:]
        if n0!=n: tree={c for q in pads if q[0]==n for c in cells(q)}; rest=P
        free=lambda i,j,l:ed<=i<NX-ed and ed<=j<NY-ed and not(own[l].get((i,j),set())-{n})
        while rest:
            tg={c:q for q in rest for c in cells(q)}
            bx=[(q[1]/G,q[2]/G) for q in rest]
            hf=lambda i,j:min(max(abs(i-a),abs(j-c)) for a,c in bx)
            pq=[(hf(c[0],c[1]),0,c,None) for c in tree]; heapq.heapify(pq); came={}; best={c:0 for c in tree}; end=None
            while pq:
                _,g,c,pr=heapq.heappop(pq)
                if c in came: continue
                came[c]=pr
                if c in tg: end=c; break
                i,j,l=c
                for di,dj in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                    k=(i+di,j+dj,l)
                    if k in came or not free(*k): continue
                    ng=g+(1.414 if di and dj else 1)*(BACK if l else 1)
                    if pr and pr[2]==l and (i-pr[0],j-pr[1])!=(di,dj): ng+=.8
                    if ng<best.get(k,1e9): best[k]=ng; heapq.heappush(pq,(ng+hf(k[0],k[1]),ng,k,c))
                k=(i,j,1-l)
                if k not in came and (i,j) not in tvia and free(*k) and not(viab.get((i,j),set())-{n}):
                    ng=g+VIA[C]
                    if ng<best.get(k,1e9): best[k]=ng; heapq.heappush(pq,(ng+hf(i,j),ng,k,c))
            if end is None: return None,n0
            tot+=best[end]; path=[end]
            while came[path[-1]] is not None: path.append(came[path[-1]])
            q=tg[end]; rest.remove(q); tree|=set(path)|set(cells(q)); out.append((n0,path))
            for i,j,l in path[::2]+[path[-1]]: block(n,i*G,j*G,TW/2,TW/2,(l,))
            for u,v in zip(path,path[1:]):
                if u[2]!=v[2]: block(n,u[0]*G,u[1]*G,C[1]/2,C[1]/2,(0,1))
    return out,tot
names=sorted({q[0] for q in pads}-{'','GND','#H','#S','#P'})
def search(seed):
    rounds=RUNDEN
    rnd=random.Random(seed); best=None; order=names[:]; rnd.shuffle(order)
    order.sort(key=lambda n:cls(n)!=FAULT)   # wide ones first, they need the room
    for t in range(rounds):
        r,c=route(order)
        if r is None: order.remove(c); order.insert(0,c)
        else:
            if best is None or c<best[1]: best=(r,c,order[:])
            order=best[2][:]; i,j=rnd.sample(range(len(order)),2); order[i],order[j]=order[j],order[i]
    return best
# routing order found by "--suche" (several minutes); without it the board is rebuilt from this list in seconds
ORDER={'schalter':'SNJ3 LOOP_GND PI2 SNJ2 OUJ2 OC3 SC3 A3 IN3 RTN2 OUT2 OC2 RO2 PI3 A2 INR3 SC2 INR2 OUJ3 RTN3 OUT3 SND2 B3 B2 SND3 RO3 IN2','buchsen':'LOOP_GND SNJ2 GLB_B GLB_A RTN3 SNJ3 INR3 OUJ3 OUJ2 RTN2 INR2 LOOP_GND~'}[WAS].split()
if '--suche' in sys.argv:
    RUNDEN=int(sys.argv[3]) if len(sys.argv)>3 else 36
    with multiprocessing.get_context('fork').Pool(6) as pool: found=[x for x in pool.map(search,range(1,7)) if x]
    best=min(found,key=lambda x:x[1]); print('ORDER',' '.join(best[2]))
else:
    r,c=route(ORDER)
    if r is None: sys.exit('no path for '+c+', run with --suche')
    best=(r,c,ORDER)
print('route',best and best[1])
def tr(n,l,a,c):
    t=p.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetLayer((F,B)[l]); t.SetWidth(mm(cls(n)[0])); t.SetNet(net(base(n))); b.Add(t)
def via(n,x,y):
    v=p.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(mm(cls(n)[2])); v.SetWidth(mm(cls(n)[1])); v.SetNet(net(base(n))); b.Add(v)
for n,x1,y1,x2,y2,w in STUB:
    t=p.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetLayer(F); t.SetWidth(mm(w)); t.SetNet(net(n)); b.Add(t)
used=[]; nv=0
def exact(n,c):
    for q in pads:
        if base(q[0])==base(n) and c[2] in q[5] and abs(q[1]-c[0]*G)<=.13 and abs(q[2]-c[1]*G)<=.13: return (q[1],q[2])
for n,path in best[0]:
    k=0
    for z in (path[0],path[-1]):
        e=exact(n,z)
        if e: tr(n,z[2],e,(z[0]*G,z[1]*G)) if math.dist(e,(z[0]*G,z[1]*G))>.001 else None
    while k<len(path)-1:
        a=path[k]
        if path[k+1][2]!=a[2]: via(n,a[0]*G,a[1]*G); used.append((a[0]*G,a[1]*G)); nv+=1; k+=1; continue
        d=(path[k+1][0]-a[0],path[k+1][1]-a[1]); m=k+1
        while m<len(path)-1 and path[m+1][2]==a[2] and (path[m+1][0]-path[m][0],path[m+1][1]-path[m][1])==d: m+=1
        tr(n,a[2],(a[0]*G,a[1]*G),(path[m][0]*G,path[m][1]*G)); k=m
print('vias',nv)
segs=[(p.ToMM(t.GetStart().x)-OX,p.ToMM(t.GetStart().y)-OY,p.ToMM(t.GetEnd().x)-OX,p.ToMM(t.GetEnd().y)-OY) for t in b.GetTracks()]
def ds2(x,y,s):
    a,c,e,g=s; L=(e-a)**2+(g-c)**2; t=0 if L==0 else max(0,min(1,((x-a)*(e-a)+(y-c)*(g-c))/L)); return math.dist((x,y),(a+t*(e-a),c+t*(g-c)))
wid=[p.ToMM(t.GetWidth())/2 for t in b.GetTracks()]
def room(x,y,rad):   # copper of radius rad at x,y keeps clear of every other net (both layers)
    if not(rad+.6<x<W-rad-.6 and rad+.6<y<H-rad-.6): return False
    if any(ds2(x,y,s)<rad+CL+.05+w for s,w in zip(segs,wid)): return False
    return all(math.hypot(max(0,abs(x-q[1])-q[3]),max(0,abs(y-q[2])-q[4]))>rad+CL+.05 for q in pads+stubs if q[0]!='GND')
st=[]
def gvia(x,y): st.append((x,y)); via('GND',x,y)
def gtrack(x1,y1,x2,y2):
    t=p.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetLayer(F); t.SetWidth(mm(.6)); t.SetNet(net('GND')); b.Add(t)
for x1,y1,x2,y2 in sum(TIES.values(),[]): gvia(x2,y2); gtrack(x1,y1,x2,y2)
# every SMD ground pad gets its own via next to it, the diodes get three
for f in b.GetFootprints():
    for q in f.Pads():
        if (f.GetReference() in ('J1','J2') and q.GetNumber()!='MP') or q.GetNetname()!='GND' or q.GetAttribute()!=p.PAD_ATTRIB_SMD: continue
        c=q.GetPosition(); cx,cy=p.ToMM(c.x)-OX,p.ToMM(c.y)-OY; spots=[]
        for i in range(-16,17):
            for j in range(-16,17):
                x,y=round((cx+i*G)/G)*G,round((cy+j*G)/G)*G; d=math.dist((x,y),(cx,cy))
                if in_text(x,y) or not room(x,y,.4): continue
                if any(z[5]==(0,) and abs(x-z[1])<z[3]+.55 and abs(y-z[2])<z[4]+.55 for z in pads+stubs): continue
                if any(z[0]=='GND' and z[5]==(0,1) and abs(x-z[1])<z[3]+.7 and abs(y-z[2])<z[4]+.7 for z in pads): continue
                if all(room(cx+(x-cx)*k/12,cy+(y-cy)*k/12,.3) for k in range(13)): spots.append((d,x,y))
        need=3 if f.GetReference() in ('D2','D3') else 1; got=0
        for d,x,y in sorted(spots):
            if got==need: break
            if any(math.dist((x,y),u)<1 for u in st): continue
            gvia(x,y); got+=1
            gtrack(cx,cy,x,y)
        if got<need: print('GND via missing at',f.GetReference(),got,'of',need)
for i in range(2,int(W),2):
    for j in range(2,int(H),2):
        if not in_text(i,j) and all(ds2(i,j,s)>.7+w for s,w in zip(segs,wid)) and all(max(abs(i-q[1])-q[3],abs(j-q[2])-q[4])>.9 for q in pads+stubs) and all(math.dist((i,j),u)>6 for u in st): gvia(i,j)
for ly in (F,B):
    z=p.ZONE(b); z.SetLayer(ly); z.SetNet(net('GND')); z.SetLocalClearance(mm(.3)); z.SetMinThickness(mm(.25))
    z.SetThermalReliefGap(mm(.4)); z.SetThermalReliefSpokeWidth(mm(.6)); z.SetPadConnection(p.ZONE_CONNECTION_THERMAL)
    o=z.Outline(); o.NewOutline()
    for x,y in ((.5,.5),(W-.5,.5),(W-.5,H-.5),(.5,H-.5)): o.Append(V(x,y))
    b.Add(z)
p.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity()
p.SaveBoard(NAME+'.kicad_pcb',b)
b=p.LoadBoard(NAME+'.kicad_pcb'); p.WriteDRCReport(b,NAME+'_drc.rpt',p.EDA_UNITS_MILLIMETRES,True)
print('unrouted',b.GetConnectivity().GetUnconnectedCount(True) if hasattr(b.GetConnectivity(),'GetUnconnectedCount') else '?')


for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()): print(f.GetReference(),{q.GetNumber():q.GetNetname() for q in f.Pads()})
S=[f.GetReference() for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()) if f.GetReference()[0]!='H' and f.GetReference()!='JP1']; M={f.GetReference():f for f in b.GetFootprints()}
JLC={'RV1':(0,3.75,0),'SW1':(0,0,180),'SW3':(0,0,90),'SW4':(0,0,90),'SW5':(0,0,90),'FH12':(0,-.25,0),'NCJ6FI':(.35,7.65,90),'NC3MAH':(3.81,6.985,180),'NMJ6HFD2':(6.35,8.115,180)}   # the pot's model is centred between lugs and pins
with open('bestueckung_cpl_v23.csv','w') as o:
    o.write('Designator,Mid X,Mid Y,Layer,Rotation\n')
    for r in S:
        # JLCPCB's switch model is turned by 90 against this footprint (SW1 lies on its side: 180). C344075 has + on the left like KiCad: no correction, although general tables list 180 for CP_Elec
        # JLC: middle of JLCPCB's part in the coordinates of the KiCad footprint and its extra rotation, found by laying JLCPCB's own footprints over these pads (0.1 mm or better)
        f=M[r]; c=f.GetPosition(); n=str(f.GetFPID().GetLibItemName()); dx,dy,dr=next((v for k,v in JLC.items() if k in n or k==r),(0,0,0)); w=math.radians(f.GetOrientationDegrees())
        X=p.ToMM(c.x)+dx*math.cos(w)+dy*math.sin(w); Y=p.ToMM(c.y)-dx*math.sin(w)+dy*math.cos(w)
        o.write('%s,%.2fmm,%.2fmm,Top,%d\n'%(r,X,-Y,(f.GetOrientationDegrees()+dr)%360))
