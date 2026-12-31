"""Laeuft mit: python3 (System, pcbnew, numpy, PIL).  python3 lieferstand_luecken.py [repo]
Prueft den ausgelieferten Stand dort, wo eingebaute Fehler von den anderen Tests nicht gefunden wurden."""
import sys,os,re,csv,math,zipfile,subprocess,tempfile,glob
import pcbnew as p,numpy as np
R=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); nf=0
def ck(ok,t,x=''): global nf; nf+=not ok; print(('ok     ' if ok else 'FEHLER ')+t,x,flush=True)
rd=lambda f:open(R+'/'+f,encoding='utf8').read(); mm=p.ToMM
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from gemeinsam import PLATINEN,BUCHSE,platinen,HERST
PCB={n:R+f'/2_Quelldateien/Platine/{n.lower()}_v23.kicad_pcb' for n in PLATINEN}; PB={n:p.LoadBoard(f) for n,f in PCB.items()}; FP={n:{f.GetReference():f for f in b.GetFootprints()} for n,b in PB.items()}; F={r:f for q in FP.values() for r,f in q.items() if r not in ('J1','J2')}   # J1 und J2 gibt es auf beiden: Kabelstecker
BE_={n:R+f'/1_Bestellung/JLCPCB/{n}/' for n in PLATINEN}; b=PB['Schalterplatine']; platinen(R+'/2_Quelldateien/Platine')   # prueft auch die Folienkabel
xy=lambda v:(mm(v.x),mm(v.y)); pad=lambda r,k:[q for q in F[r].Pads() if q.GetNumber()==k][0]; net=lambda r,k:pad(r,k).GetNetname()
TXP={n:[(q.GetText(),xy(q.GetPosition()),q.GetLayer()) for q in b_.GetDrawings() if q.GetClass()=='PCB_TEXT'] for n,b_ in PB.items()}; TX=TXP['Schalterplatine']
# 1 Bauteilnamen: naechstes eigenes Bauteil (Kante des Umrisses) ist das richtige
def dist(r,t):
    P=[xy(q.GetPosition()) for q in F[r].Pads()]; return min(math.dist(t,a) for a in P+[xy(F[r].GetPosition())])
for n,G in FP.items():
    falsch=[]
    for s,t,l in TXP[n]:
        if l==p.F_SilkS and s in G:
            m=min((r for r in G if r[0] in 'RCD' and (r[0]==s[0] or s in('RV1',)) or r==s),key=lambda r:dist(r,t))
            if m!=s: falsch.append((s,m))
    ref={s for s,t,l in TXP[n] if l==p.F_SilkS}; fehl=[r for r in G if r[0] in 'RCD' and r not in ref]
    ck(not falsch and not fehl,f'{n}: Aufdruck jedes Widerstands, Kondensators, jeder Diode am eigenen Teil',f'{falsch} ohne Namen: {fehl}')
ref={s for t in TXP.values() for s,_,l in t if l==p.F_SilkS}
# 2 Diodenstrich und Elko-Plus im Aufdruck
def silk(r): return [(xy(g.GetStart()),xy(g.GetEnd())) for g in F[r].GraphicalItems() if g.GetLayer()==p.F_SilkS and hasattr(g,'GetStart') and g.GetClass()!='FP_TEXT']
for r in ('D1','D2','D3','D4'):
    L=silk(r); k,a=xy(pad(r,'1').GetPosition()),xy(pad(r,'2').GetPosition()); c=xy(F[r].GetPosition()); u=((k[0]-c[0])/math.dist(k,c),(k[1]-c[1])/math.dist(k,c))
    ext=[(q[0]-c[0])*u[0]+(q[1]-c[1])*u[1] for s in L for q in s]; ck(max(ext)>-min(ext)+.5,f'{r}: Strich liegt an Stift 1 (Kathode)',f'{max(ext):.2f} gegen {-min(ext):.2f}')
for r,seite in (('C2','links'),('C3','links'),('C4','unten'),('C5','unten')):
    q,c=xy(pad(r,'1').GetPosition()),xy(F[r].GetPosition()); w='links' if q[0]<c[0]-1 else 'rechts' if q[0]>c[0]+1 else 'unten' if q[1]>c[1] else 'oben'; kreuz=[s for s in silk(r) if math.dist(*s)<1.2]; kl=[s for s in kreuz if math.dist(((s[0][0]+s[1][0])/2,(s[0][1]+s[1][1])/2),q)<math.dist(((s[0][0]+s[1][0])/2,(s[0][1]+s[1][1])/2),xy(pad(r,'2').GetPosition()))]
    ck(w==seite and net(r,'1')[2]=='J' and len(kreuz)==2==len(kl),f'{r}: Plus {seite}, Pluszeichen im Aufdruck dort, Buchsenseite')
rm=rd('README.md')+rd('3_Dokumentation/7_Nachbauen.md')+rd('1_Bestellung/README.md')+rd('2_Quelldateien/README.md'); ck('Plus bei C2 und C3 links, bei C4 und C5 unten' in rm and 'bei C2 und C3 rechts und bei C4 und C5 oben liegen' in rm,'README: Plus und Minusbalken gegenueber')
# 3 Rueckseite
for n,l,nr in (('Schalterplatine',p.B_SilkS,'V23 SCHALTER'),('Buchsenplatine',p.F_SilkS,'V23 BUCHSEN')): bt=[s for s,t,l_ in TXP[n] if l_==l]; ck({'MIC / LINE LEVEL ONLY','NO POWER AMP OUTPUTS - NO 48V',nr}<=set(bt),f'{n}: Warnungen und Nummer auf der Seite, die man nach dem Oeffnen sieht')
for n in PLATINEN: ck({'J1 LEFT','J2 RIGHT'}<={s for s,_,_ in TXP[n]},f'{n}: Kabelstecker beschriftet'); y={k:xy(FP[n][k].GetPosition())[0] for k in ('J1','J2')}; ck((y['J1']<y['J2'])==(n==PLATINEN[0]),f'{n}: LEFT liegt von vorn gesehen links')
c=[t for s,t,l in TX if s=='CHASSIS'][0]; ck(min(('H1','H2','H3','H4'),key=lambda h:math.dist(c,xy(F[h].GetPosition())))=='H1' and math.dist(c,xy(F['H1'].GetPosition()))<7,'CHASSIS steht an H1')
for name,(a,k) in BUCHSE.items():   # Name auf beiden Seiten am richtigen Buchsenpaar
    for l in (p.F_SilkS,p.B_SilkS):
        for j in {a,k}:
            c=[t for s,t,l_ in TXP['Buchsenplatine'] if s==name and l_==l]; e=xy(F[j].GetBoundingBox(False,False).GetCenter()); q=min(((math.dist(t,xy(F[o].GetBoundingBox(False,False).GetCenter())),o) for t in c for o in (j,)),default=(99,0)); alle_=[(math.dist((t[0],0),(xy(F[j].GetBoundingBox(False,False).GetCenter())[0],0)),s) for s,t,l_ in TXP['Buchsenplatine'] if l_==l and s in BUCHSE and (t[1]<80)==(e[1]<90)]; ck(bool(c) and min(alle_)[1]==name,f'{name} steht {"vorne" if l==p.F_SilkS else "hinten"} an {j}')
g=lambda s:[t for u,t,l in TX if u==s]; x0=xy(F['RV1'].GetPosition())[0]; ck(g('-37 dB')[0][0]<x0<g('-3 dB')[0][0],'Aufdruck FINE: -37 dB links, -3 dB rechts'); ck(len([s for s,_,_ in TXP['Buchsenplatine'] if s=='JP1 GND'])==1 and '-34 dB' in ref and '-20 dB' in ref,'Aufdruck JP1, -34 dB, -20 dB')
# 4 Loecher
for h in ('H1','H2','H3','H4'):
    q=list(F[h].Pads())[0]; d=mm(q.GetDrillSize().x); ck(2.6<=d<=2.9,f'{h}: M2,5 passt durch',f'{d:.2f} mm')
    if h!='H1':
        c=q.GetPosition(); frei=all(not z.GetFilledPolysList(l).Collide(c,p.FromMM(2.5)) for z in b.Zones() if not z.GetIsRuleArea() for l in (p.F_Cu,p.B_Cu) if z.IsOnLayer(l)) and all(math.dist(xy(c),xy(t.GetPosition()))>2.5 for t in b.GetTracks()); ck(q.GetAttribute()==p.PAD_ATTRIB_NPTH and frei,f'{h}: ohne Metall, kein Kupfer unter 5-mm-Abstandshalter')
ck(all(1.0<=mm(pad('RV1',k).GetDrillSize().x)<=1.2 for k in '123'),'Potistifte: Loch 1,0 bis 1,2 mm laut Datenblatt S. 3')
ck(all(mm(b_.GetDesignSettings().GetBoardThickness())==1.6 for b_ in PB.values()) and '**1,6 mm dick**' in rm,'Dicke 1,6 mm in Platine und Bestellung')
# 5 Maske, Paste
ohneM=[f'{r}.{q.GetNumber()}' for G in FP.values() for r,f in G.items() for q in f.Pads() if q.GetAttribute()==p.PAD_ATTRIB_PTH and not(q.IsOnLayer(p.F_Mask) and q.IsOnLayer(p.B_Mask)) or q.GetAttribute()==p.PAD_ATTRIB_SMD and not q.IsOnLayer(p.F_Mask)]; ohneP=[f'{r}.{q.GetNumber()}' for G in FP.values() for r,f in G.items() for q in f.Pads() if q.GetAttribute()==p.PAD_ATTRIB_SMD and r!='JP1' and not q.IsOnLayer(p.F_Paste)]
ck(not ohneM and not ohneP,'jedes Pad hat Lotstopp-Oeffnung, jedes SMD-Pad Paste',f'{ohneM} {ohneP}')
ck(all(not q.IsOnLayer(p.F_Paste) for q in F['JP1'].Pads()),'JP1 ohne Lotpaste, bleibt beim Bestuecken offen')
ck(all(q.GetZoneConnection()==p.ZONE_CONNECTION_FULL for r in ('D1','D2','D3','D4') for q in F[r].Pads()),'D1 bis D4 voll an der Masseflaeche')
sm=[mm(t.GetWidth()) for b_ in PB.values() for t in b_.GetTracks() if t.GetClass()!='PCB_VIA']; ck(min(sm)>=.2-1e-6 and sum(w>=.4-1e-6 for w in sm)>.5*len(sm),'Leiterbahnen mindestens 0,2 mm, meist 0,4 mm',f'{len(sm)} Stuecke, schmalste {min(sm):.2f} mm')
# 6 Werte Platine = Stueckliste
BOMS={n:{x:r for r in csv.DictReader(open(d+'stueckliste_bom_v23.csv')) for x in r['Designator'].split(',')} for n,d in BE_.items()}; bom={x:r for q in BOMS.values() for x,r in q.items()}
for n,q in BOMS.items(): ck(set(q)=={r for r in FP[n] if r[0]!='H' and r!='JP1'},f'{n}: Stueckliste nennt genau die Teile dieser Platine')
soll={'R1':'10k','R2':'10k','R4':'100R','R7':'4k7','R8':'4k7','R9':'220R','R10':'22k','R11':'22k','R12':'22k','R13':'22k','R14':'10R','R15':'10R','R16':'10R','R17':'10R','R18':'300R','R19':'300R','C1':'10n','C2':'22u 63V','C3':'22u 63V','C4':'22u 63V','C5':'22u 63V','D1':'S3MA','D2':'S3MA','D3':'S3MA','D4':'S3MA','D5':'SMF15CA','D6':'SMF15CA','D7':'SMF15CA','D8':'SMF15CA'}
ck(all(F[r].GetValue()==v for r,v in soll.items()),'Werte auf der Platine'); n=lambda s:re.sub(r'^4\.7k','4k7',s.split()[0]).replace('nF','n').replace('uF','u'); ck(all(n(bom[r]['Comment'])==v.split()[0] for r,v in soll.items()),'Werte in der Stueckliste = Platine',str([(r,bom[r]['Comment'],v) for r,v in soll.items() if n(bom[r]['Comment'])!=v.split()[0]]))
ck('0.1%' in bom['R1']['Comment'] and 'ERJ-P08' in bom['R14']['Comment'] and 'bidirectional' in bom['D5']['Comment'] and '63V' in bom['C2']['Comment'],'Zusaetze in der Stueckliste')
# Teiletitel aus der JLCPCB-Bibliothek
import json
T_={'C17936':'1206W4F4701T5E','C136889':'RT1206BRD0710KL','C17887':'1206W4F3000T5E','C17901':'1206W4F1000T5E','C17957':'1206W4F2200T5E','C25830':'1206W4F2202T5E','C1846':'1206B103K500NT','C48928301':'S3MA','C4064522':'ERJ-P08F10R0V','C123803':'SMF15CA','C344075':'EEEFK1J220XP','C2921532':'ATE2D-2M3-10-Z','C18213420':'R09542N0-FB12.5A7.0-A103-005','C596731':'FH12-16S-0.5SH(55)','C368484':'NCJ6FI-H','C5154126':'NC3MAH','C368491':'NMJ6HFD2-AU'}
for c in sorted({r['JLCPCB Part #'] for r in bom.values()}):
    d=json.load(open(R+'/5_Tests/Skripte/ende_zu_ende_daten.json'))['teile'][c]['typ']; ck(d==T_[c],f'{c} ist {T_[c]}',d)
# 7 Gerber-Attribute
for n in PLATINEN:
    z=zipfile.ZipFile(BE_[n]+'gerber_v23.zip')
    for e,a,q in (('F_Cu.gtl','Copper,L1,Top','Positive'),('B_Cu.gbl','Copper,L2,Bot','Positive'),('F_Mask.gts','Soldermask,Top','Negative'),('B_Mask.gbs','Soldermask,Bot','Negative'),('F_Paste.gtp','Paste,Top','Positive'),('F_Silkscreen.gto','Legend,Top','Positive'),('B_Silkscreen.gbo','Legend,Bot','Positive'),('Edge_Cuts.gm1','Profile,NP',None)):
        s=z.read([x for x in z.namelist() if x.endswith(e)][0]).decode(); ck(a in s and '%MOMM*%' in s and (not q or 'FilePolarity,'+q in s),f'{n} {e}: {a}, mm, {q}')
    for e in ('-PTH.drl','-NPTH.drl'): s=z.read([x for x in z.namelist() if x.endswith(e)][0]).decode(); ck('METRIC' in s and 'INCH' not in s,f'{n} {e}: metrisch')
    ck(open(BE_[n]+'bestueckung_cpl_v23.csv').readline().strip()=='Designator,Mid X,Mid Y,Layer,Rotation' and open(BE_[n]+'stueckliste_bom_v23.csv').readline().strip()=='Comment,Designator,Footprint,JLCPCB Part #',f'{n}: Kopfzeilen von CPL und BOM')
# 8 README-Befehle ergeben dieselbe ZIP; Generator ergibt dieselbe Platine
tmp=tempfile.mkdtemp(); q=rd('2_Quelldateien/README.md'); q=q[q.index('### Platinen neu erzeugen'):]; q=re.search(r'```bash\n(.*?)```',q,re.S)[1]; schleife=q[q.index('for P in'):].replace('../../2_Quelldateien',R+'/2_Quelldateien'); L_=[]
for P_ in ('schalter','buchsen'): L_.append(subprocess.Popen(['bash','-c',schleife.replace('for P in schalter buchsen;',f'for P in {P_};')],cwd=tmp,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))   # beide zugleich
for l in L_: l.wait()

def kl(s):   # D-Nummern sind frei waehlbar: jede Zeichnung mit ihrer Blendenform vergleichen
    ap={}; cur=None; o=[]; rl=lambda t:round(float(t),4); xy_=('','')
    for l in s.splitlines():
        if m:=re.match(r'%ADD(\d+)(\w+),(.*)\*%',l):
            v=[rl(q) for q in m[3].split('X')]; k=m[2]
            if k in 'OR' and len(v)==2 and k=='O' and v[0]==v[1]: k,v='C',v[:1]
            if k=='RoundRect': v=[v[0]]+sorted(zip(v[1:9:2],v[2:9:2]))
            ap[m[1]]=(k,str(v))
        elif m:=re.match(r'D(\d\d+)\*',l): cur=ap[m[1]]
        elif m:=re.match(r'X(-?\d+)Y(-?\d+)D0([123])\*',l):
            if m[3]=='3': o.append((cur,m[1],m[2]))
            elif m[3]=='1': o.append(('L',cur if 0 else '',*sorted([xy_,(m[1],m[2])])))
            xy_=(m[1],m[2])
        elif re.match(r'(T|X)',l): o.append(('B',l))
    return sorted(map(str,o))
for n in PLATINEN:
    k=n.lower().replace('platine',''); d=f'{tmp}/build/{k}/'; z=zipfile.ZipFile(BE_[n]+'gerber_v23.zip')
    neu={f:open(d+'gerber/'+f).read() for f in os.listdir(d+'gerber') if not f.endswith('gbrjob')}; alt={f:z.read(f).decode() for f in z.namelist()}
    ab=[f for f in set(neu)|set(alt) if kl(neu.get(f,''))!=kl(alt.get(f,''))]; ck(len(neu)==10 and not ab,f'{n}: Generator + README-Befehle ergeben genau die bestellten Gerber',str(ab))
    ck(open(d+'bestueckung_cpl_v23.csv').read()==open(BE_[n]+'bestueckung_cpl_v23.csv').read(),f'{n}: Generator ergibt genau die bestellte CPL')
    al=lambda q:{f.GetReference():(f.GetValue(),sorted((a.GetNumber(),a.GetNetname()) for a in f.Pads())) for f in q.GetFootprints()}; ck(al(p.LoadBoard(d+n.lower()+'_v23.kicad_pcb'))==al(PB[n]),f'{n}: Generator ergibt dieselben Werte und Netze wie die Platine')
# 9 Bilder aktuell
from PIL import Image
def bild(a,b_,t,lim=3):
    A,B=Image.open(a).convert('L'),Image.open(b_).convert('L'); w=(600,round(600*A.height/A.width)); d=np.abs(np.asarray(A.resize(w),float)-np.asarray(B.resize(w),float)); ck(A.width*B.height*.99<A.height*B.width<A.width*B.height*1.01 and d.mean()<lim,t+' ist aktuell',f'mittlere Abweichung {d.mean():.2f} von 255')
    B=B.resize(A.size); d=np.abs(np.asarray(A,float)-np.asarray(B,float)); h,w=(v//12*12 for v in d.shape); m=d[:h,:w].reshape(h//12,12,w//12,12).mean((1,3)).max(); ck(m<1,t+': auch jede einzelne Stelle',f'groesstes 12x12-Feld {m:.0f} von 255')
for n in PLATINEN: subprocess.run(['python3',R+'/2_Quelldateien/Platine/platine_bild.py',PCB[n],tmp+'/pl.png'],capture_output=True); bild(R+f'/4_Bilder/{n.lower()}.png',tmp+'/pl.png',f'{n.lower()}.png')
subprocess.run(['python3',R+'/2_Quelldateien/Platine/schaltplan_bild.py',tmp+'/s.svg']); os.mkdir(tmp+'/bs'); subprocess.run(['python3',R+'/2_Quelldateien/Gehaeuse/beschriftung.py',tmp+'/bs'])
for s,o,n in ((tmp+'/s.svg','s.png','schaltplan.png'),(tmp+'/bs/front_bild.svg','f.png','front.png'),(tmp+'/bs/gehaeuse_bild.svg','g.png','gehaeuse.png')):
    subprocess.run(['rsvg-convert','-w',str(Image.open(R+'/4_Bilder/'+n).width),'-o',tmp+'/'+o,s]); bild(R+'/4_Bilder/'+n,tmp+'/'+o,n)
# 10 Schaltplan: Werte und Plus
sp=rd('2_Quelldateien/Platine/schaltplan_bild.py'); W=dict(re.findall(r"'(R\d+) (\d+(?:,\d)? k?Ω)",sp)); w2=lambda s:float(s.replace(',','.').split()[0].replace('Ω',''))*(1e3 if 'k' in s else 1); pv=lambda s:float(re.sub('[kR]','.',s).rstrip('.'))*(1e3 if 'k' in s else 1)
ck({'R1','R2','R7','R8','R9','R10','R11','R12','R13','R18','R19','R4'}<=set(W) and all(w2(v)==pv(F[r].GetValue()) for r,v in W.items()),'Schaltplan: Widerstandswerte = Platine',str(W))
d2=rd('3_Dokumentation/2_Schaltung.md'); DW={r:m[1] for m in re.finditer(r'^\| ((?:R\d+(?:, | bis )?)+) \| ([\d,]+ k?Ω)',d2,re.M) for r in ([f'R{i}' for i in range(int(m[0].split('|')[1].split(' bis ')[0].strip()[1:]),int(m[0].split('|')[1].split(' bis ')[1].strip()[1:])+1)] if ' bis ' in m[0].split('|')[1] else re.findall(r'R\d+',m[1]))} if False else {}
for m in re.finditer(r'^\| (R[^|]*) \| ([\d,]+ k?Ω)',d2,re.M):
    k=m[1]; L=[f'R{i}' for i in range(*(lambda a:(a[0],a[1]+1))(list(map(int,re.findall(r'\d+',k)))))] if 'bis' in k else re.findall(r'R\d+',k)
    for r in L: DW[r]=m[2]
ck(len(DW)==16 and all(w2(v)==pv(F[r].GetValue()) for r,v in DW.items()),'Schaltungsdoku: alle 16 Widerstandswerte = Platine',str(len(DW)))
J={m[0]:m[1] for m in re.findall(r'^\| (INPUT|RETURN|SEND|OUTPUT) \| [^|]* \| (GND|LOOP_GND) \| Ton \+ \| Ton − \|',d2,re.M)}; ck(J=={n:net(j,'1') for n,j in ((n,x) for n,(x,_) in BUCHSE.items())},'Schaltungsdoku: Pin 1 je Buchse, 2 = +, 3 = -')
# 11 README: Kontakttabelle und Lage nach Neutrik-Zeichnungen
ck('Schaft ist Pin 1, Spitze ist Pin 2, Ring ist Pin 3' in d2 and all(net(a,x)==net(k,y) for a,k in BUCHSE.values() for x,y in zip('123','STR')),'Klinke: Schaft 1, Spitze 2, Ring 3 in Doku und Platine')
ck(all(net(a,'G')==('GND' if n in ('INPUT','OUTPUT') else '') for n,(a,_) in BUCHSE.items()),'Gehaeusekontakt G nur an INPUT und OUTPUT mit GND verbunden')
# Einkaufslisten der Haendler = Tabelle der Bestellanleitung (Nummer und Anzahl)
be=rd('1_Bestellung/README.md')
for h in ('Mouser',):
    L=list(csv.DictReader(open(R+f'/1_Bestellung/{h}/einkaufsliste.csv',encoding='utf8'))); T3=[z_ for z_ in be.splitlines() if z_.startswith('|') and re.search(rf'\| {h}[^|]*\|$',z_)]
    ck(len(L)==len(T3)>0 and all(any(q['Herstellernummer'] in z_ and z_.startswith(f"| {q['Anzahl pro Box']} |") for z_ in T3) for q in L),f'Einkaufsliste {h} = Bestellanleitung',f'{len(L)} Teile')
# 12 Links
for f in subprocess.run(['git','-C',R,'ls-files','*.md'],capture_output=True,text=True).stdout.split() or ['README.md']+['3_Dokumentation/'+x for x in os.listdir(R+'/3_Dokumentation')]:
    s=rd(f); kap=[]
    for l in re.findall(r'(?:\]\(|src=")([^)"\s]+)',s):
        if l.startswith('http'): continue
        a,_,h=l.partition('#'); q=os.path.normpath(os.path.join(R,os.path.dirname(f),a)) if a else R+'/'+f
        if not os.path.exists(q): kap.append(l); continue
        if h:
            H=[re.sub(r'[^\w\- äöüß]','',re.sub(r'[*`]','',t).strip().lower()).replace(' ','-') for t in re.findall(r'^#+ (.*)$',open(q,encoding='utf8').read(),re.M)]
            if h not in H: kap.append(l)
    ck(not kap,f'Links in {f}',str(kap))
# 13 Teilenummern in der Doku = Stueckliste
nr={r['JLCPCB Part #'] for r in bom.values()}; ck(all(c in nr for c in re.findall(r'C\d{5,}',rm)),'README nennt nur Nummern aus der Stueckliste'); ck('SPK-010A' in rm and 'SPK-016' not in rm and HERST['kabel']['typ'] in rm and 'NMJ6HCD2' not in rm and '**Oberseite (Top Side)**' in rm,'README: Knopf, Klinke, Oberseite')
print(f'ERGEBNIS: {nf} FEHLER'); sys.exit(bool(nf))
