"""Passen die Teile auch mit Fertigungs- und Bauteiltoleranzen, und stimmen Modell, Doku, Bestelldateien und Zeichnungen ueberein?
python passung_testen.py platine.json   (braucht cadquery, pdftotext, pdftoppm). Sollwerte: gemeinsam.py"""
import cadquery as cq,numpy as np,sys,os,re,math,itertools,tempfile,subprocess
from gemeinsam import *
from OCP.BRepAdaptor import BRepAdaptor_Surface
cyl=lambda f:BRepAdaptor_Surface(f.wrapped).Cylinder()
PJ=sys.argv[1]; melde=Pruefer(); TOL=FERT['biegen']; VS=MONT['platine_versatz']
g=modell(PJ); eng=modell(PJ,f'--toleranz=-{TOL}'); P=g['parts']; GEHAE,DEC=P['Gehaeuse'],P['Deckel']; EG,ED=eng['parts']['Gehaeuse'],eng['parts']['Deckel']
T,CW,CH,CD,Y0,Y1,SH,SX,SZ,XK,XX,XJ=(g[k] for k in ('T','CW','CH','CD','Y0','Y1','SH','SX','SZ','XK','XX','XJ')); DB=g['D']['buchsen']; bb=lambda s:s.val().BoundingBox()
d_=lambda a,b:a.val().distance(b.val()); vol=lambda a,b:sum(o.Volume() for o in a.intersect(b).vals()); SCH,POT,KNO=TEIL('SCHALTER'),TEIL('POTI'),HERST['knopf']
pos={r:(g['PX'](v[0]),g['PZ'](v[1])) for r,v in g['D']['pos'].items()}; HOL=[(g['PX'](a),g['PZ'](b)) for a,b in g['D']['holes']]
# 1. Loecher: bestellte STEP-Datei gegen Tabelle in der Doku, Zeichnung und Platine
L=set(); GROSS=LOCH('Kombibuchsen')[0][4]
for n in ('gehaeuse','deckel'):
    for e in cq.importers.importStep(BEST+n+'.step').edges('%CIRCLE').vals():
        if abs(e.Length()-2*math.pi*e.radius())>1e-3 and abs(2*e.radius()-GROSS)>1e-3: continue      # ganze Kreise und die Kombiloecher mit ihrem Schlitz, keine Biegungen
        c,b=e.arcCenter(),e.BoundingBox(); d=round(2*e.radius(),2)
        if b.zlen<1e-3 and min(abs(c.z),abs(c.z-CH))<.01: L.add(('Oben' if c.z>1 else 'Unten',round(c.x,2),round(c.y,2),d))
        if b.ylen<1e-3 and abs(c.y)<.01: L.add(('Vorne',round(c.x,2),round(CH-c.z,2),d))
        if b.ylen<1e-3 and abs(c.y-CD)<.01: L.add(('Hinten',round(CW-c.x,2),round(CH-c.z,2),d))
D={(s,round(x,2),round(y,2),d) for s,_,x,y,d in BOHR}
melde(L==D and len(D)==len(BOHR),f'{len(L)} Loecher: STEP-Datei = Tabelle in der Doku',sorted(L^D)[:6] or '')
def pdftext(f): return subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
ZT={n:pdftext(BEST+f'zeichnung_{n}.pdf') for n in ('gehaeuse','deckel')}; Z=ZT['gehaeuse']; ZL=set(); GEW=0
for n,q in ZT.items():
    for a,x,y,d,m in re.findall(r'^\s*([FTBK])\d+\s+([\d.]+)\s+([\d.]+)\s+(?:dia ([\d.]+)|(M2\.5))',q,re.M):
        if m: GEW+=1; continue
        ZL.add(({'F':'Vorne','T':'Oben','B':'Unten','K':'Hinten'}[a],float(x),round(CD-float(y),2) if a=='T' else float(y),float(d)))
melde(ZL==L,f'Lochtabellen der Zeichnungen = STEP-Dateien ({len(ZL)} Loecher)',sorted(ZL^L)[:6] or ''); melde(GEW==len([p for p in P if p.startswith('Schraube Deckel')]),f'Zeichnung nennt {GEW} Gewinde fuer die Deckelschrauben')
melde(all(any(l[0]=='Vorne' and math.dist(l[1:3],(pos[r][0],CH-pos[r][1]))<.01 and abs(l[3]-2*g['LH'])<.01 for l in L) for r in g['SWP']),'Loecher liegen genau vor den Schaltern der Platine')
ph=sorted((round(x,2),round(CH-y,2)) for s,n,x,y,d in BOHR if 'Abstandshalter' in n); melde(ph==sorted((round(a,2),round(b,2)) for a,b in HOL),f'{len(ph)} Abstandshalter genau vor den Loechern der Platine')
steg=min(math.dist(a[1:3],b[1:3])-(a[3]+b[3])/2 for a,b in itertools.combinations(L,2) if a[0]==b[0]); melde(steg>=FERT['loch_abstand_min'],f'schmalster Steg zwischen zwei Loechern {steg:.1f} mm, JLCCNC verlangt {FERT["loch_abstand_min"]:g}')
rand=min(min(l[1],CW-l[1])-l[3]/2 for l in L); melde(rand>=FERT['loch_abstand_min'],f'schmalster Rand neben einem Loch {rand:.2f} mm')
# 2. Blech: Dicke, Biegeradius, Aussenmass, Spalt auch bei ungenauer Biegung
melde(T==BLECH and abs(g['RA']-FERT['radius_aussen_bei_2mm'])<.01,f'Blech {T:g} mm wie in der Doku, Biegeradius aussen {g["RA"]:g} mm wie bei JLCCNC')
RA=g['RA']; frei_={'Vorne':lambda x,y,q:min(x-RA,CW-x-RA,CH-y-RA)-q,'Unten':lambda x,y,q:min(x,CW-x,CD-y,y-RA)-q,'Oben':lambda x,y,q:min(CD-RA-y,y)-q,'Hinten':lambda x,y,q:min(y-RA,CH-y)-q}; bg=min(frei_[l[0]](*l[1:3],l[3]/2) for l in L)
melde(bg>0,f'kein Loch in einer Biegung, naechstes {bg:.1f} mm daneben'); sl=CD-RA-(g['TOPY']+g['KT']); melde(sl>=1,f'Schlitz fuer die PUSH-Taste endet {sl:.1f} mm vor der Biegung')
u,v=bb(GEHAE),bb(DEC); melde(np.allclose([max(u.xmax,v.xmax)-min(u.xmin,v.xmin),max(u.zmax,v.zmax)-min(u.zmin,v.zmin),max(u.ymax,v.ymax)-min(u.ymin,v.ymin)],[AUSSEN[k] for k in 'BHT'],atol=.01),'Aussenmass wie in der Doku: '+' x '.join(f'{AUSSEN[k]:g}' for k in 'BHT')+' mm')
melde(abs(d_(GEHAE,DEC)-SPALT)<.02,f'Spalt zwischen Gehaeuse und Deckel {SPALT:g} mm wie in der Doku'); melde(vol(ED,EG)<.01,f'Deckel passt auch bei {TOL:g} mm engerer Fertigung, noch {d_(EG,ED):.2f} mm Luft')
for n,s in (('Gehaeuse',GEHAE),('Deckel',DEC)): melde(s.val().isValid() and len(s.solids().vals())==1,f'{n}: ein zusammenhaengendes, gueltiges Blech')
for n,s in (('Gehaeuse',GEHAE),('Deckel',DEC)):   # ueberall gleich dick: Volumen = halbe Oberflaeche ohne Schnittkanten mal Dicke
    zy=[f for f in s.faces('%CYLINDER').vals()]; ra=sorted({round(cyl(f).Radius(),2) for f in zy if round(cyl(f).Radius(),2) in (round(g['RI'],2),round(g['RA'],2))}); melde(ra==[round(g['RI'],2),round(g['RA'],2)] and abs(ra[1]-ra[0]-T)<.01,f'{n}: Biegungen innen {ra[0]:g} und aussen {ra[-1]:g} mm, also gleich dick')
# 3. Hebel in beiden Stellungen, Platine verschoben, Loecher kleiner
hebel={}
for r,(X,Z_) in g['SWP'].items():
    h=next(a for a,f in g['farbe'][r] if f=='chrom'); y=Y0-SCH['gehaeuse_hoehe']-SCH['buchse_laenge']+SCH['hebel_dreh']; w=[h,h.rotate((X,y,Z_),(X+(r!='SW1'),y,Z_+(r=='SW1')),SCH['hebel_winkel']),h.rotate((X,y,Z_),(X+(r!='SW1'),y,Z_+(r=='SW1')),-SCH['hebel_winkel'])]
    w.sort(key=lambda s:math.dist((bb(s).center.x,bb(s).center.z),(X,Z_))); hebel[r]=w[:2]
m=min(d_(h.translate((a,0,b)),EG) for r in hebel for h in hebel[r] for a,b in ((VS,0),(-VS,0),(0,VS),(0,-VS))); melde(m>GRENZ['hebel_luft'],f'Hebel streifen nie: {2*len(hebel)} Stellungen, Platine {VS:g} mm verschoben, Loch {TOL:g} mm kleiner: noch {m:.2f} mm Luft')
rein=max(max(abs(getattr(bb(h),k)-g['SWP'][r][i]) for k,i in (('xmin',0),('xmax',0),('zmin',1),('zmax',1))) for r in hebel for h in hebel[r]); melde(eng['LH']-rein>GRENZ['hebel_einbau'],f'schraege Hebel gehen beim Einschieben durch: brauchen {2*rein:.1f} mm, kleinstes Loch {2*eng["LH"]:.1f} mm')
# 4. Bedienung: Knopf, Hebel und Front
kn=cq.Workplane('XZ',origin=(SX,g['KU'],SZ)).circle(KNO['d']/2+.2).extrude(KNO['l']); m,r=min((d_(kn,h),r) for r in hebel for h in hebel[r]); melde(m>GRENZ['knopf_zu_hebel'],f'Knopf bis zum naechsten Hebel ({r}), alle Stellungen: {m:.1f} mm Platz')
m=min(d_(a,b) for r,s in itertools.combinations(hebel,2) for a in hebel[r] for b in hebel[s]); melde(m>GRENZ['hebel_zu_hebel'],f'Hebel zu Hebel mindestens {m:.1f} mm')
luft=-g['KU']; ra=zahl(re.search(r'\*\*etwa ([\d,]+) mm Abstand zur Front\*\*',LIES)[1]); gw=POT['schulter']+POT['gewinde_l']-Y0
melde(luft>MONT['poti_kuerzer'] and ra-gw>=GRENZ['knopf_zu_gewinde'],f'Knopf haelt {ra:g} mm Abstand laut README, Modell {luft:.1f}; Gewinde des Potis endet {gw:.1f} mm vor der Front')
m=g['KU']-(SH-POT['achse_l']); bo=re.search(r'KU-([\d.]+),KU,3\)',open(GEH+'gehaeuse_modell.py').read()); melde(float(bo[1])>=m+.5,f'Achse stoesst im Knopf nicht an: steckt {m:.1f} mm, Bohrung {bo[1]} mm')
hoch={'Elko':TEIL('ELKO')['hoehe'],'Schalter':SCH['gehaeuse_hoehe'],'Poti ohne Gewinde':POT['schulter']}; m=Y0-T-TOL-max(hoch.values())-VS; melde(m>GRENZ['bauteil_zu_front'],f'hoechstes Bauteil {max(hoch.values()):g} mm, im unguenstigsten Fall noch {m:.1f} mm bis zur Front')
fi=LOCH('FINE')[0][4]; melde(fi-TOL-POT['gewinde_d']>.5 and gw>-T,f'Gewinde des Potis steckt frei im {fi:g}-mm-Loch')
# 5. Stecker nebeneinander, auch neben Schrauben, Muttern und PUSH-Taste
B_=HERST['buchsen']; ST={}
for n,X in zip(('INPUT','RETURN'),XK): ST[n]=g['Cz'](X,g['TOPY'],CH+9,CH+60,B_['KOMBI']['stecker_d']/2)
for n,X,XJ_ in zip(('SEND','OUTPUT'),XX,XJ): ST['XLR '+n]=g['Cz'](X,g['XLRY'],-60,-6,B_['XLR']['stecker_d']/2); ST['Klinke '+n]=g['Cz'](XJ_,g['JACKY'],-60,-9,B_['KLINKE']['stecker_d']/2)
m=min(d_(a,b) for a,b in itertools.combinations(ST.values(),2)); melde(m>GRENZ['stecker_zu_stecker'],f'alle {len(ST)} Stecker gleichzeitig: {m:.1f} mm Abstand')
m=min((d_(s,P[p]),n,p) for n,s in ST.items() for p in P if p.startswith(('Schraube','Ring','XLR')) and p.split()[-1]!=n.split()[-1] and not (n.startswith('XLR') and p.startswith('XLR'))); melde(m[0]>GRENZ['stecker_zu_teil'],f'Stecker zu fremden Teilen: {m[0]:.1f} mm ({m[1]} - {m[2]})')
m=min(d_(kn,s) for s in ST.values()); melde(m>GRENZ['knopf_zu_stecker'],f'Knopf zu Steckern {m:.0f} mm')
# 6. Schrauben laut Bestellanleitung: Anzahl, Laenge, Eingriff
M25=SCHR['M2,5']; gang=lambda l:l/M25['steigung']; PCB=g['PCB']
n,l=kauf('Schraube für die Platine','M2,5'); melde(n==len(HOL) and gang(l-PCB)>=GRENZ['gewindegaenge'] and l-PCB<7,f'Platine: {n} x M2,5 x {l:g}: {gang(l-PCB):.0f} Gewindegaenge')
n,l=kauf('Schraube für den Deckel','M2,5'); ds=[p for p in P if p.startswith('Schraube Deckel')]; melde(n==len(ds) and l>=2*T+SPALT and gang(T)>=GRENZ['gewindegaenge'],f'Deckel: {n} x M2,5 x {l:g}: geht ganz durch die Lasche, {gang(T):.1f} Gewindegaenge')
ln=lambda p:max(bb(P[p]).xlen,bb(P[p]).ylen,bb(P[p]).zlen)-1.6; melde(all(abs(ln(p)-l)<.01 for p in ds),'Deckelschrauben im Modell so lang wie bestellt')
fremd=[k for k in P if k not in ('Gehaeuse','Deckel') and not k.startswith('Schraube Deckel')]; m=min((d_(P[a],P[b]),a,b) for a in ds for b in fremd if a!=b); melde(m[0]>=GRENZ['schraube_zu_bauteil'],f'Deckelschrauben beruehren nichts: {m[0]:.2f} mm ({m[1]} - {m[2]})')
n,l=kauf('Schraube für die Kombi- und XLR-Buchsen','2,9'); melde(n==2*sum(len(B_[k]['schrauben']) for k in ('KOMBI','XLR')) and l>=T+SCHR['blechschraube_min'],f'Kombi- und XLR-Buchsen: {n} x 2,9 x {l:g}')
# alle Buchsen sitzen fest auf einer Platine: Luft in den Loechern, auch bei kleineren Loechern
for art,r_,q in (('KOMBI',B_['KOMBI']['zylinder'][0][0],eng['LB']),('XLR',B_['XLR']['zylinder'][0][0],eng['LX']),('KLINKE',B_['KLINKE']['zylinder'][0][0],eng['LK'])): melde(q-r_>=GRENZ['buchse_zu_loch']-TOL/2+1e-9 or q-r_>=0,f'{art}: ringsum {q+TOL/2-r_:.2f} mm Luft, bei {TOL:g} mm kleinerem Loch noch {q-r_:.2f} mm')
# 7. Loetstellen hinter der Platine gegen Buchsen und Laschen
hin=[g['Cy'](g['PX'](a),g['PZ'](b),Y1,Y1+MONT['loetstift_laenge'],MONT['loetstift_radius']).val() for r,pp in g['D']['pads'].items() if r[:2] in ('SW','RV') for a,b,_ in pp]
vor=[g['Cy'](g['QX'](a),g['PZ'](b),g['YC0']-(HERST['buchsen'][DB['pos'][r][3]]['stift']-PCB),g['YC0'],MONT['loetstift_radius']).val() for r,pp in DB['pads'].items() if DB['pos'][r][3] in HERST['buchsen'] for a,b,d in pp if d]
hin,vor=(cq.Workplane(cq.Compound.makeCompound(q)) for q in (hin,vor)); W_=lambda n:P[n]
m=d_(hin,P['Buchsenplatine']); melde(m>GRENZ['loetstift_zu_buchse'],f'Loetstellen der Schalterplatine bis zur Buchsenplatine: {m:.1f} mm'); m=d_(vor,P['Platine']); melde(m>GRENZ['loetstift_zu_buchse'],f'Loetstellen der Buchsenplatine bis zur Schalterplatine: {m:.1f} mm')
m=d_(hin,vor); melde(m>GRENZ['loetstift_zu_buchse'],f'Loetstellen beider Platinen zueinander: {m:.1f} mm'); m=min((d_(vor,P[n]),n) for n in P if n.startswith(('Schraube Platine','Abst'))); melde(m[0]>GRENZ['loetstift_zu_buchse'],f'Loetstellen der Buchsenplatine bis {m[1]}: {m[0]:.1f} mm')
# Folienkabel: vom vorderen Stecker gerade nach oben, durch beide Schlitze, von oben in den hinteren Stecker
KA=HERST['kabel']; STEIF=KA['versteifung']+KA['versteifung_toleranz']
for k,r in enumerate(('J1','J2')):
    q=[(D_,f,D_['pos'][r],next((a,b) for a,b in D_['schlitze'] if a[0]<D_['pos'][r][0]<b[0])) for D_,f in ((g['D'],g['PX']),(DB,g['QX']))]; xm=[f(p_[0]) for _,f,p_,_ in q]; sm=[f((a[0]+b[0])/2) for _,f,_,(a,b) in q]; zs=[g['PZ']((a[1]+b[1])/2) for *_,(a,b) in q]
    melde(max(xm+sm)-min(xm+sm)<.01 and abs(zs[0]-zs[1])<.01,f'Kabel {r}: beide Stecker und beide Schlitze liegen genau hintereinander')
    br=min(b[0]-a[0] for *_,(a,b) in q); ho=min(b[1]-a[1] for *_,(a,b) in q); melde(br>=KA['breite']+1 and ho>=GRENZ['schlitz_hoehe'],f'Kabel {r}: Schlitze {br:.1f} x {ho:.1f} mm fuer {KA["breite"]} mm breites Kabel')
    for n,o,(_,_,p_,(a,b)) in zip((r,r+' hinten'),('vorn','hinten'),q): m=g['PZ'](b[1])-bb(P[n]).zmax; melde(m>=STEIF,f'Kabel {r} {o}: Schlitz {m:.1f} mm vom Stecker entfernt, steifes Kabelende hoechstens {STEIF} mm, geht also gerade hinein')
    weg=2*(zs[0]-g['PZ'](DB['pos'][r][1]))+g['YC1']-Y0; melde(KA['laenge']-KA['laenge_toleranz']-weg>=GRENZ['kabel_reserve'],f'Kabel {r}: Weg etwa {weg:.0f} mm, vom kuerzesten Kabel bleiben {KA["laenge"]-KA["laenge_toleranz"]-weg:.0f} mm fuer die Schlaufe')
# 8. Abstandshalter und Gewinde
def zyl(s): return {(round(c.Radius(),2),abs(round(c.Axis().Direction().X())),abs(round(c.Axis().Direction().Y())),round(c.Axis().Location().X(),2),round(c.Axis().Location().Y(),2),round(c.Axis().Location().Z(),2)) for c in (cyl(f) for f in s.faces('%CYLINDER').vals())}
ab=[P[k] for k in P if k.startswith('Abstandshalter')]; lg=zahl(re.search(r'Abstandshalter sind \*\*([\d,]+) mm lang\*\*',DOKU)[1]); melde(len(ab)==len(HOL) and all(abs(bb(a).ymax-T-lg)<.01 and abs(bb(a).ymin)<.01 and bb(a).xlen<=GRENZ['pfosten_d_max'] for a in ab),f'{len(ab)} Abstandshalter {lg:g} mm lang wie in der README, vorn buendig')
m=re.search(r'inside ([\d.]+) mm \(total ([\d.]+) mm\)',re.sub(r'\s+',' ',Z)); melde(m and float(m[1])==lg and float(m[2])==lg+T,f'Zeichnung: Abstandshalter {m and m[1]} mm innen, {m and m[2]} mm gesamt')
kern=M25['kernloch']/2; zg,zd=zyl(GEHAE),zyl(DEC)
def fluchtet(gew,frei): G=[c for c in gew if abs(c[0]-kern)<.01]; return len(G),all(any(f[1:3]==c[1:3] and f[0]>kern+.3 and max(abs(f[3+i]-c[3+i]) for i in range(3) if not (i==0 and c[1] or i==1 and c[2] or i==2 and not c[1] and not c[2]))<.01 for f in frei) for c in G)
(a,ok1),(b,ok2)=fluchtet(zg,zd),fluchtet(zd,zg); melde(ok1 and ok2 and a+b==len(ds),f'jedes der {a+b} Deckelgewinde fluchtet mit einem Loch im anderen Blech')
# 9. Aufdruck: nur auf ebenem Blech, Namen auf der richtigen Seite, Dateien aktuell
bs=tempfile.mkdtemp(); subprocess.run([sys.executable,GEH+'beschriftung.py',bs],check=True); BE=GEH+'beschriftung/'; namen=[f for f in os.listdir(BE)]
melde(sorted(namen)==sorted(f for f in os.listdir(bs) if f.endswith('.svg') and '_bild' not in f) and all(open(BE+f).read()==open(bs+'/'+f).read() for f in namen),'Beschriftung ist aktuell')
subprocess.run([sys.executable,GEH+'zeichnung.py',PJ,bs],check=True,capture_output=True); from PIL import Image
def bild(f,n): subprocess.run(['pdftoppm','-r','150','-gray',f,f'{bs}/{n}'],check=True); return [np.asarray(Image.open(f'{bs}/{x}')).astype(int) for x in sorted(os.listdir(bs)) if x.startswith(n+'-')]
for f in ('zeichnung_gehaeuse.pdf','zeichnung_deckel.pdf','aufdruck.pdf'): A,B2=bild(BEST+f,'a'+f[:-4]),bild(f'{bs}/{f}','b'+f[:-4]); melde(len(A)==len(B2)>1 and all(x.shape==y.shape and abs(x-y).max()<40 for x,y in zip(A,B2)),f'{f} passt zum Modell ({len(A)} Seiten)')
gr=GRENZ['druck_zu_kante']; px=20   # Punkte je mm
RAND_={'vorne':(CW,CH,RA,RA,CH-g['ZT'],RA),'unten':(CW,CD,g['T']+g['SP'],g['T']+g['SP'],RA,CD-g['YR']),'oben':(CW,CD,0,0,RA,0),'links':(CD,CH,CD-g['YR'],RA,CH-g['ZT'],RA),'rechts':(CD,CH,RA,CD-g['YR'],CH-g['ZT'],RA)}   # Breite, Hoehe, nicht bedruckbar links, rechts, oben, unten
for f,(w,h,l,r_,o,u) in RAND_.items():
    subprocess.run(['rsvg-convert','-z',str(px*25.4/96),'-o',f'{bs}/{f}.png',f'{BE}{f}.svg'],check=True); a=np.asarray(Image.open(f'{bs}/{f}.png').convert('RGBA'))[:,:,3]>40; Y,X=np.where(a); X=X/px; Y=Y/px
    ok=X.min()>=l+gr and X.max()<=w-r_-gr and Y.min()>=o+gr and Y.max()<=h-u-gr and abs(a.shape[1]/px-w)<.1 and abs(a.shape[0]/px-h)<.1
    if f in ('links','rechts'):   # Laschen: dort ist die Kante gebogen und eingeschnitten
        t=X if f=='rechts' else CD-X; q=CH-Y; ok&=not ((t>g['YR']-RA-gr)&(q>g['TH'][0]-2)&(q<g['TH'][1]+2)).any() and not ((q>g['ZT']-RA-gr)&(t>g['TV'][0]-2)&(t<g['TV'][1]+2)).any()
    lo=[(x,y if f!='oben' else CD-y,d) for s_,n,x,y,d in BOHR if s_.lower()==f and 'Abstandshalter' not in n]
    if f=='oben': kopf=[(x,CD-y,SCHR['kopf_d'] if d<=3.2 else d) for s_,n,x,y,d in BOHR if s_=='Oben']; lo=kopf; ok&=not any(((abs(X-x)<g['KB'])&(Y<CD-g['TOPY'])&(Y>CD-g['TOPY']-g['KT'])).any() for x in XK)
    if f=='unten': lo=[(x,y,SCHR['kopf_d'] if d<=3.2 else d) for x,y,d in lo]
    frei=not lo or min((np.hypot(X-x,Y-y)-d/2).min() for x,y,d in lo)>0
    melde(ok and frei,f'Aufdruck {f}: nur auf ebenem Blech, nicht in Loechern, unter Schrauben oder in Biegungen',f'x {X.min():.1f} bis {X.max():.1f}, y {Y.min():.1f} bis {Y.max():.1f}')
kopfz=open(GEH+'beschriftung.py').read(); kz={}; exec(kopfz[kopfz.index('W,H,D='):kopfz.index('U=lambda')],kz)
melde((kz['W'],kz['H'],kz['D'])==(CW,CH,CD) and all(np.allclose(kz[a],b,atol=.05) for a,b in (('KO',XK),('XL',XX),('KL',XJ),('YO',g['TOPY']),('YX',g['XLRY']),('YK',g['JACKY']))),'Masse in beschriftung.py = Modell')
def enden(f,y,links=False):   # Lage der farbigen Linien an der Kante zur Nachbarseite
    a=np.asarray(Image.open(f'{bs}/{f}.png').convert('RGBA')); z=a[int(y*px)]; m=z[:,3]>128; i=np.where(np.diff(np.r_[0,m.astype(int),0]))[0].reshape(-1,2); return [(round(float(p+q)/2/px,1),tuple(int(c) for c in z[(p+q)//2][:3])) for p,q in i]
e=g['RA']+.4; melde(enden('vorne',e)==enden('oben',CD-e)!=[],'Linien gehen ueber die obere Kante an derselben Stelle in derselben Farbe weiter',str([x for x,_ in enden('vorne',e)])); melde(enden('vorne',CH-e)==enden('unten',e)!=[],'Linien gehen ueber die untere Kante an derselben Stelle in derselben Farbe weiter',str([x for x,_ in enden('unten',e)]))
wo=lambda t,n:[float(x) for x in re.findall(r'<text x="([\d.]+)"[^>]*>'+n+'</text>',t)]; okk=True
for n,(j,_) in BUCHSE.items():
    f='oben' if n in ('INPUT','RETURN') else 'unten'; X=g['mitte'](j,lambda q:q[2]>=1.2 and (q[2]==1.2 and abs(q[1]-17.4)<.1 if f=='oben' else abs(q[1]-47.22)<.1)); w=wo(open(f'{BE}{f}.svg').read(),n); okk&=len(w)==1 and abs(w[0]-X)<4 and abs(bb(P[('Buchse ' if f=='oben' else 'XLR ')+n]).center.x-X)<1 and all(abs(w[0]-X)<abs(w[0]-x) for x in (XK if f=='oben' else XX) if abs(x-X)>1)
melde(okk,'INPUT, RETURN, SEND, OUTPUT: Modell und Beschriftung auf der Seite der Platinenanschluesse')
# 10. Dateien aktuell
def gleich(a,b): return abs(a.val().Volume()-b.val().Volume())<.5 and abs(vol(a,b)-a.val().Volume())<.5
def stl(f): a=np.fromfile(f,dtype=np.uint8)[84:].reshape(-1,50)[:,12:48].copy().view('<f4').reshape(-1,3); return set(map(tuple,(np.round(a,2)+0.).tolist()))
mit=cq.Workplane(cq.Compound.makeCompound([GEHAE.val()]+[a.val() for a in ab]))
for n,s,m in (('gehaeuse',GEHAE,mit),('deckel',DEC,DEC)): cq.exporters.export(m,f'{bs}/{n}.stl',tolerance=.05); melde(gleich(s,cq.importers.importStep(f'{BEST}{n}.step')) and stl(f'{GEH}{n}.stl')==stl(f'{bs}/{n}.stl'),f'{n}.step und {n}.stl sind aktuell')
melde.ende('alles passt')
