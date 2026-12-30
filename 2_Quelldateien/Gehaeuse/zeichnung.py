"""Fertigungszeichnungen 1:1 und Druckvorlage fuer den Blechfertiger: python zeichnung.py platine.json ausgabeordner   (braucht cadquery, rsvg-convert, pdftocairo, pdfunite)
Alle Masse kommen aus gehaeuse_modell.py. Texte englisch, weil JLCCNC sie liest."""
import sys,os,re,html,subprocess,tempfile
import cadquery as cq
from cadquery.occ_impl.exporters.svg import getSVG
H=os.path.dirname(os.path.abspath(__file__)); PJ,OUT=sys.argv[1:3]; tmp=tempfile.mkdtemp(); os.makedirs(OUT,exist_ok=True)
q=open(H+'/gehaeuse_modell.py').read(); alt=sys.argv; sys.argv=['x',PJ,tmp]; g={'__name__':'m'}; exec(q[:q.index('# ---------------------------------------------------------------- PRUEFUNG')],g); sys.argv=alt
CW,CH,CD,T=(g[k] for k in ('CW','CH','CD','T')); W,HO=297,210
z=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.')
# Ansicht von aussen: Punkt (x,y,z) -> (rechts, unten) auf dem Blatt
SICHT={'FRONT':(CW,CH,lambda x,y,h:(x,CH-h)),'TOP':(CW,CD,lambda x,y,h:(x,CD-y)),'BOTTOM':(CW,CD,lambda x,y,h:(x,y)),'BACK':(CW,CH,lambda x,y,h:(CW-x,CH-h)),'LEFT':(CD,CH,lambda x,y,h:(CD-y,CH-h)),'RIGHT':(CD,CH,lambda x,y,h:(y,CH-h))}
def linien(s,sicht):   # sichtbare Kanten als Pfade in Blattkoordinaten
    f=SICHT[sicht][2]; o=[f(0,0,0),f(1,0,0),f(0,1,0),f(0,0,1)]; X=[o[i][0]-o[0][0] for i in (1,2,3)]; Y=[-(o[i][1]-o[0][1]) for i in (1,2,3)]
    pl=cq.Plane(origin=(0,0,0),xDir=tuple(X),normal=cq.Vector(*X).cross(cq.Vector(*Y)).toTuple()); v=s.val().moved(cq.Location(pl).inverse)
    r=getSVG(v,{'showHidden':False,'showAxes':False,'projectionDir':(0,0,1),'width':200,'height':200}); r=r[r.index('<g'):]
    return ''.join(f'<path d="{d}"/>' for d in re.findall(r'<path d="([^"]+)"',r)),o[0]
def loecher(s,sicht):  # runde Loecher in der Aussenflaeche dieser Seite: (rechts, unten, Durchmesser, Tiefe unter der Aussenflaeche)
    f=SICHT[sicht][2]; k,vz,a={'FRONT':(1,1,0),'BACK':(1,-1,CD),'LEFT':(0,1,0),'RIGHT':(0,-1,CW),'BOTTOM':(2,1,0),'TOP':(2,-1,CH)}[sicht]; L=set()
    for e in s.edges('%CIRCLE').vals():
        b=e.BoundingBox(); d=(b.xlen,b.ylen,b.zlen); c=e.arcCenter().toTuple(); t=vz*(c[k]-a)
        if d[k]<1e-3 and t<T+1 and (abs(e.Length()-2*3.14159265*e.radius())<1e-3 or abs(e.radius()-g['LB'])<1e-3): u=f(*c); L.add((round(u[0],2),round(u[1],2),round(2*e.radius(),2)))
    return sorted(L)
def txt(x,y,t,s=2.6,a='start',b=0,c='#000'): return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{s}" text-anchor="{a}" font-weight="{700 if b else 400}" fill="{c}">{html.escape(t)}</text>'
def art(d,teil):       # Bedeutung eines Lochs, abgeleitet aus dem Modell
    for r,n in ((g['LH'],'clear hole, switch lever'),(4,'clear hole, potentiometer'),(g['LB'],'opening with slot, see note 3'),(g['LX'],'clear hole, connector'),(g['LK'],'clear hole, jack'),(1.6,'clear hole'),(1.5,'clear hole, lid screw')):
        if abs(d-2*r)<.02: return n,f'dia {z(d)}'
    if abs(d-4.22)<.02: return 'press-in standoff M2.5, see note 3',f'dia {z(d)}'
    if abs(d-2.1)<.02: return 'tapped hole','M2.5 through'
    raise SystemExit(f'Loch {d} hat keine Bedeutung')
tab=[]
def ansicht(teil,s,sicht,X,Y,kz):
    w,h,_=SICHT[sicht]; p,o=linien(s,sicht); q=f'<g transform="translate({X+o[0]:.3f} {Y+o[1]:.3f}) scale(1 -1)" fill="none" stroke="#000" stroke-width=".2">{p}</g>'
    q+=txt(X,Y-7,sicht+' VIEW',4,b=1)+txt(X,Y-3,f'{z(w)} x {z(h)} overall, seen from outside',2.4)+f'<path d="M{X-2} {Y}H{X}V{Y-2}" fill="none" stroke="#06c" stroke-width=".25"/>'+txt(X-1,Y-.8,'0',2.2,'end',1,'#06c')
    for i,(x,y,d) in enumerate(loecher(s,sicht)):
        n=f'{kz}{i+1}'; tab.append((n,x,y,*art(d,teil)[::-1])); q+=f'<path d="M{X+x-d/2-1} {Y+y}h{d+2}M{X+x} {Y+y-d/2-1}v{d+2}" stroke="#c00" stroke-width=".1"/>'+(txt(X+x,Y+y-1.2,n,3,'middle',1,'#06c') if d>9 else txt(X+x+d/2+.5,Y+y-d/2-.1,n,2.2,'start',1,'#06c'))
    return q
def blatt(name,inhalt): open(f'{tmp}/{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{HO}mm" viewBox="0 0 {W} {HO}" font-family="Arial,Liberation Sans,sans-serif"><rect width="100%" height="100%" fill="#fff"/>{inhalt}</svg>'); subprocess.run(['rsvg-convert','-f','pdf','-o',f'{tmp}/{name}.pdf',f'{tmp}/{name}.svg'],check=True)
def kopf(t,n,von=2): return txt(15,13,f'Insert Bypass Switcher V23: {t}',5.5,b=1)+txt(15,19,f'Sheet {n} of {von}. Scale 1:1 on A4 when printed at 100 %. All dimensions in mm. The STEP file is the master.',2.8)
def tabelle(X,Y,zeilen,spalten=(0,13,33,53,80)):
    q=''
    for i,r in enumerate([('Hole','right','down','size','use')]+zeilen): q+=''.join(txt(X+s,Y+i*4.4,t if isinstance(t,str) else z(t),2.7,b=i==0) for s,t in zip(spalten,r))
    return q
def notizen(X,Y,N):
    q=txt(X,Y-6,'NOTES',4,b=1); y=Y
    for i,t in enumerate(N):
        for j,l in enumerate(t.split('\n')): q+=txt(X+(0 if j==0 else 4.4),y,(f'{i+1}. ' if j==0 else '')+l,2.7); y+=4
        y+=1.2
    return q
strecke=f'<path d="M15 200h100M15 198v4M65 198.5v3M115 198v4" stroke="#000" stroke-width=".3"/>'+txt(65,196,'check: exactly 100 mm',2.6,'middle')
allg=[f'Material: aluminium 5052, sheet thickness {z(T)} mm. Inner bend radius {z(g["RI"])} mm\n(outer {z(g["RA"])} mm), or your standard tool closest to it. Keep the outside dimensions.',
 'Tolerances: holes +/-0.1, cut edges +/-0.1, bends +/-0.3 mm and +/-1 degree. Deburr all edges.']
ob=['Finish: powder coating, matte black, outside. Keep all threads free of coating.',
 'Print: see aufdruck.pdf, 4 colours on black. Nothing is printed on bent areas.']
hoch=g['Y0']-T
G_,D_=g['parts']['Gehaeuse'],g['parts']['Deckel']
# Gehaeuse
blatt('g1',kopf('ENCLOSURE BODY (gehaeuse.step), 1 pc per box',1,3)+ansicht('G',G_,'FRONT',25,45,'F')+ansicht('G',G_,'BOTTOM',145,45,'B')+txt(25,122,'Front edge of BOTTOM view is at the top.',2.6)+txt(25,126,'Front edge is at the left in the RIGHT view and at the right in the LEFT view (sheet 2).',2.6)+txt(25,130,'Blue 0: origin of the hole table on sheet 2, corner of the finished box (the body itself is '+z(CH-g['ZT'])+' mm lower and '+z(CD-g['YR'])+' mm shorter than the box).',2.6)+strecke)
t2=ansicht('G',G_,'RIGHT',148,45,'R')+ansicht('G',G_,'LEFT',222,45,'L')
blatt('g3',kopf('ENCLOSURE BODY (gehaeuse.step), 1 pc per box',3,3)+ansicht('G',G_,'TOP',25,45,'T')+ansicht('G',G_,'BACK',145,45,'K')+txt(25,122,'Front edge of TOP view is at the bottom. T and K holes are the threads in the five small tabs.',2.6))
blatt('g2',kopf('ENCLOSURE BODY (gehaeuse.step), 1 pc per box',2,3)+tabelle(15,30,tab)+t2+notizen(148,136,allg+[
 f'F holes marked press-in: 4 self-clinching BLIND standoffs M2.5, flush with the outside, clear height\ninside {z(hoch)} mm (total {z(hoch+T)} mm), body diameter max. 5 mm, similar to BSO-M2.5-{z(hoch+T)}. Adjust the\nhole ({z(4.22)} mm) to your hardware. The box needs exactly {z(hoch)} mm. Threads open to the inside.']+ob+[
 'Bare metal, no coating: outer faces of the five small tabs (tapped M2.5), the whole inside and the\ninner ends of the 4 standoffs. They connect the shield electrically.']))
nG=len(tab); tab.clear()
# Deckel
blatt('d1',kopf('LID (deckel.step), 1 pc per box',1)+ansicht('D',D_,'TOP',25,45,'T')+ansicht('D',D_,'BACK',145,45,'K')+txt(25,122,'One bend only. Front edge of TOP view is at the bottom.',2.6)+strecke)
blatt('d2',kopf('LID (deckel.step), 1 pc per box',2)+tabelle(15,30,tab)+notizen(148,36,allg+[
 f'The two dia {z(2*g["LB"])} openings have a slot towards the back edge: {z(2*g["KB"])} mm wide, centred on the hole,\nending {z(g["KT"])} mm behind the hole centre (see STEP). Inner corners max. R0.5.']+ob+[
 'Bare metal, no coating: the whole inside, above all around the five screw holes (dia 3). It connects\nthe shield electrically.',
 f'Fits on top of and behind the body (gehaeuse.step) with {z(g["SP"])} mm gap.']))
for n in 'gd': subprocess.run(['pdfunite',*[f'{tmp}/{n}{i}.pdf' for i in (1,2,3) if os.path.exists(f'{tmp}/{n}{i}.pdf')],f"{OUT}/zeichnung_{'gehaeuse' if n=='g' else 'deckel'}.pdf"],check=True)
# Druckvorlage: Schrift als Umrisse
subprocess.run([sys.executable,H+'/beschriftung.py',tmp],check=True); S=[]
for i,(n,sicht,t) in enumerate((('vorne','FRONT','gehaeuse.step'),('oben','TOP','deckel.step'),('unten','BOTTOM','gehaeuse.step'),('links','LEFT','gehaeuse.step'),('rechts','RIGHT','gehaeuse.step'))):
    w,h,_=SICHT[sicht]; s=G_ if t[0]=='g' else D_; v=re.sub(r'^<svg[^>]*>|</svg>$','',open(f'{tmp}/{n}.svg').read()); p,o=linien(s,sicht); X,Y=(W-w)/2,40
    blatt(f'a{i}',kopf('PRINT',i+1,5)+txt(15,25,f'PRINT on {t}, {sicht} view, seen from outside. Grey area and thin lines show the sheet metal, do not print them.',2.8)
      +f'<rect x="{X}" y="{Y}" width="{w}" height="{h}" fill="#1f1f1e"/><g transform="translate({X+o[0]:.3f} {Y+o[1]:.3f}) scale(1 -1)" fill="none" stroke="#777" stroke-width=".1">{p}</g><g transform="translate({X} {Y})" fill="#fff" font-weight="700">{v}</g>'
      +''.join(f'<rect x="{20+j*45}" y="130" width="8" height="8" fill="{c}" stroke="#000" stroke-width=".2"/>'+txt(30+j*45,135.5,f'{k} {c}',2.8) for j,(k,c) in enumerate((('white','#ffffff'),('green','#4ade80'),('orange','#fb923c'),('blue','#38bdf8'))) if c in v or c=='#ffffff'))
    subprocess.run(['pdftocairo','-svg',f'{tmp}/a{i}.pdf',f'{tmp}/b{i}.svg'],check=True); subprocess.run(['rsvg-convert','-f','pdf','-o',f'{tmp}/c{i}.pdf',f'{tmp}/b{i}.svg'],check=True); S.append(f'{tmp}/c{i}.pdf')
subprocess.run(['pdfunite',*S,OUT+'/aufdruck.pdf'],check=True); print(nG,'Loecher im Gehaeuse,',len(tab),'im Deckel')
