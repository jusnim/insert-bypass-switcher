#!/usr/bin/env python3
"""Ende-zu-Ende-Test: aus den Bestelldaten wird am Rechner eine Box gebaut, gemessen und benutzt.

  python3 ende_zu_ende_testen.py [Projektordner] [--wav=Ordner] [--ohne-sabotage]

Laeuft mit normalem python3, noetig ist nur numpy. Kein KiCad, kein ngspice.
Jede Stufe benutzt nur das Ergebnis der vorigen und die ausgelieferten Dateien:
  1 FERTIGEN  Gerber beider Platinen -> Kupferinseln        4 GEHAEUSE  STL und Beschriftung passen zu Platine und Funktion
  2 BESTUECKEN  BOM und CPL -> Bauteile auf dem Kupfer      5 MESSEN  Multimeter-Tabelle der README
  3 VERBINDEN  Folienkabel und Buchsen nach Anleitung       6 BENUTZEN  Ton, Brummen, Stoerfall 48 V
  7 GEGENPROBE  eingebaute Fehler muessen in der richtigen Stufe auffallen
Ergebnis der Stufe 6 ist auch hoerbar: --wav=Ordner schreibt Quelle, DRY und WET des Mikrofon-Aufbaus.
Fremdwissen (Bauteile, Buchsen, Normen) steht mit Quelle in ende_zu_ende_daten.json neben diesem Skript.
"""
import sys,os,re,io,json,csv,math,zipfile,hashlib,time,wave,copy
import xml.etree.ElementTree as ET
from collections import defaultdict,Counter
import numpy as np
HIER=os.path.dirname(os.path.abspath(__file__))
ARG=[a for a in sys.argv[1:] if not a.startswith('--')]
REPO=ARG[0] if ARG else os.path.join(HIER,'..','..')
if not os.path.exists(os.path.join(REPO,'README.md')): sys.exit('Bitte den Projektordner als erstes Argument angeben')
OPT={a.split('=')[0]:a.split('=')[-1] for a in sys.argv[1:] if a.startswith('--')}
MINUS='−'
zahl=lambda s:float(s.replace(MINUS,'-').replace(',','.'))
dB=lambda x:20*math.log10(max(abs(x),1e-15))

class Stufe:
    """sammelt Pruefungen einer Stufe"""
    def __init__(s,nr,name,laut): s.nr,s.name,s.laut,s.fehler,s.n=nr,name,laut,[],0; laut and print(f'\n--- Stufe {nr}: {name} ---')
    def __call__(s,ok,text):
        s.n+=1; ok=bool(ok)
        if not ok: s.fehler.append(text)
        if s.laut: print(('ok      ' if ok else 'FEHLER  ')+f'{s.nr} {text}')
        return ok
class Bund(dict):
    """Vereinigung von Knoten (Loetstellen, Kabel, geschlossene Kontakte)"""
    def find(s,a):
        s.setdefault(a,a)
        while s[a]!=a: s[a]=s[s[a]]; a=s[a]
        return a
    def join(s,a,b): s[s.find(a)]=s.find(b)

# ---------------------------------------------------------------- Stufe 1
RES=.05; RAND=1.0
_cache={}
def gemerkt(f):
    def g(*a):
        k=(f.__name__,)+tuple(hashlib.md5(x).hexdigest() if isinstance(x,bytes) else x for x in a)
        if k not in _cache: _cache[k]=f(*a)
        return _cache[k]
    return g
def gerber(txt):
    """liest einen Gerber: Liste (art, daten, netz); art: blitz(Form,x,y) strich(d,x0,y0,x1,y1) flaeche(punkte)"""
    ap,mac,out={}, {}, []; pos=(0,0); akt=None; netz=None; reg=None; pol='D'
    txt=txt.replace('\r',''); i=0
    for m in re.finditer(r'%(.*?)%|([^%*]*)\*',txt,re.S):
        if m.group(1) is not None:
            b=m.group(1).strip()
            if b.startswith('AM'):
                t=[x.strip().replace('\n','') for x in b.split('*') if x.strip()]; mac[t[0][2:]]=[x for x in t[1:] if not x.startswith('0 ')]
            for c in b.split('*'):
                c=c.strip()
                if c.startswith('ADD'):
                    q=re.match(r'ADD(\d+)([A-Za-z_]\w*),?(.*)',c); ap[q[1]]=(q[2],[float(v) for v in q[3].split('X')] if q[3] else [])
                elif c.startswith('TO.N,'): netz=c[5:]
                elif c.startswith('TD'): netz=None
                elif c in('LPD','LPC'): pol=c[2]
                elif c.startswith('MO'): assert c=='MOMM','Einheit nicht mm'
                elif c.startswith('FS'): assert c=='FSLAX46Y46','unerwartetes Zahlenformat'
            continue
        c=m.group(2).strip()
        if not c or c.startswith('G04'): continue
        if c=='G36': reg=[]; continue
        if c=='G37': out.append(('flaeche',reg,netz,pol)); reg=None; continue
        if re.fullmatch(r'D\d\d+',c): akt=c[1:]; continue
        q=re.fullmatch(r'(?:G0?1)?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0([123])',c)   # Boegen gibt es nur im Aufdruck, dort reicht die Sehne
        if q:
            neu=(int(q[1])/1e6 if q[1] else pos[0],-int(q[2])/1e6 if q[2] else pos[1])   # y nach unten positiv
            if reg is not None: reg.append(neu)
            elif q[3]=='1': out.append(('strich',(ap[akt][1][0],*pos,*neu),netz,pol))
            elif q[3]=='3': out.append(('blitz',(ap[akt],*neu),netz,pol))
            pos=neu
        elif c in('G02','G03'): assert reg is None,'Bogen in einer Flaeche'
        elif c in('G01','G75','M02','G90','G71'): pass
        else: raise ValueError('unbekannter Gerber-Befehl '+c[:30])
    return out,mac
def form(ap,mac):
    """Blende -> Liste von ('kreis',d,x,y) | ('viel',punkte) | ('strich',d,x0,y0,x1,y1), y nach unten"""
    n,p=ap
    if n=='C': return [('kreis',p[0],0,0)]
    if n=='R': a,b=p[0]/2,p[1]/2; return [('viel',[(-a,-b),(a,-b),(a,b),(-a,b)])]
    if n=='O':
        d=min(p[:2]); a,b=(p[0]-d)/2,(p[1]-d)/2; return [('strich',d,-a,-b,a,b)]
    o=[]
    for z in mac[n]:
        w=[eval(re.sub(r'\$(\d+)',lambda q:repr(p[int(q[1])-1]),t.replace('x','*')),{'__builtins__':{}}) for t in z.split(',')]
        if w[0]==1: o.append(('kreis',w[2],w[3],-w[4]))
        elif w[0]==20: o.append(('strich',w[2],w[3],-w[4],w[5],-w[6]))
        elif w[0]==4: o.append(('viel',[(w[3+2*k],-w[4+2*k]) for k in range(int(w[2])+1)]))
        else: raise ValueError('Makro '+z)
    return o
class Bild:
    """Rasterbild einer Lage"""
    def __init__(s,x0,y0,x1,y1): s.x0,s.y0=x0-RAND,y0-RAND; s.nx,s.ny=int((x1-x0+2*RAND)/RES)+1,int((y1-y0+2*RAND)/RES)+1; s.a=np.zeros((s.ny,s.nx),bool)
    def px(s,x,y): return int((x-s.x0)/RES),int((y-s.y0)/RES)
    def strich(s,d,xa,ya,xb,yb,v=True):
        r=d/2; i0,j0=s.px(min(xa,xb)-r,min(ya,yb)-r); i1,j1=s.px(max(xa,xb)+r,max(ya,yb)+r)
        i0,j0=max(i0,0),max(j0,0); X=s.x0+(np.arange(i0,i1+2)+.5)*RES; Y=(s.y0+(np.arange(j0,j1+2)+.5)*RES)[:,None]
        dx,dy=xb-xa,yb-ya; L=dx*dx+dy*dy; t=np.clip(((X-xa)*dx+(Y-ya)*dy)/L,0,1) if L else 0
        m=(X-xa-t*dx)**2+(Y-ya-t*dy)**2<=r*r+1e-9; z=s.a[j0:j1+2,i0:i1+2]; z[m[:z.shape[0],:z.shape[1]]]=v
    def viel(s,P,v=True):
        P=np.array(P); i0,j0=s.px(*P.min(0)); i1,j1=s.px(*P.max(0)); i0,j0=max(i0-1,0),max(j0-1,0); W,H=i1-i0+4,j1-j0+4; M=np.zeros((H,W),np.int32)
        for (xa,ya),(xb,yb) in zip(P,np.roll(P,-1,0)):
            if ya==yb: continue
            if ya>yb: xa,ya,xb,yb=xb,yb,xa,ya
            k0=math.ceil((ya-s.y0)/RES-.5); k1=math.ceil((yb-s.y0)/RES-.5)
            if k1<=k0: continue
            k=np.arange(k0,k1); x=xa+(s.y0+(k+.5)*RES-ya)*(xb-xa)/(yb-ya); c=np.ceil((x-s.x0)/RES-.5).astype(int)-i0
            np.add.at(M,(k-j0,np.clip(c,0,W-1)),1)
        m=np.cumsum(M,1)%2==1; z=s.a[j0:j0+H,i0:i0+W]; z[m[:z.shape[0],:z.shape[1]]]=v
@gemerkt
def lage(b,rahmen):
    """Kupferlage -> (Inselnummer je Bildpunkt, Objekte)"""
    obj,mac=gerber(b.decode()); B=Bild(*rahmen)
    for art,d,netz,pol in obj:
        v=pol=='D'
        if art=='strich': B.strich(*d,v)
        elif art=='flaeche': B.viel(d,v)
        else:
            for f in form(d[0],mac):
                if f[0]=='kreis': B.strich(f[1],d[1]+f[2],d[2]+f[3],d[1]+f[2],d[2]+f[3],v)
                elif f[0]=='strich': B.strich(f[1],d[1]+f[2],d[2]+f[3],d[1]+f[4],d[2]+f[5],v)
                else: B.viel([(d[1]+x,d[2]+y) for x,y in f[1]],v)
    a=B.a; st=a.copy(); st[:,1:]&=~a[:,:-1]; lauf=np.cumsum(st.ravel()).reshape(a.shape)*a   # Laeufe je Zeile
    m=a[:-1]&a[1:]; paare=np.unique(np.stack([lauf[:-1][m],lauf[1:][m]],1),axis=0); n=int(lauf.max()); v=list(range(n+1))
    def f(i):
        while v[i]!=i: v[i]=v[v[i]]; i=v[i]
        return i
    for p,q in paare.tolist(): v[f(p)]=f(q)
    wurzel=np.array([f(i) for i in range(n+1)]); wurzel[0]=0
    return B,wurzel[lauf],obj
def bohrungen(txt):
    T={};L=[];akt=None
    for z in txt.splitlines():
        m=re.match(r'T(\d+)C([\d.]+)',z)
        if m: T[m[1]]=float(m[2]); continue
        if re.fullmatch(r'T\d+',z): akt=z[1:]; continue
        q=re.findall(r'X(-?[\d.]+)Y(-?[\d.]+)',z)
        if q: L.append((T[akt],*[(float(a),-float(b)) for a,b in q]))
    return L
class Platine: pass
PLATINEN=('Schalterplatine','Buchsenplatine')
class Zusatz:
    """gibt einer Stufe den Namen der Platine mit"""
    def __init__(s,S,n): s.S,s.n=S,n
    def __call__(s,ok,text): return s.S(ok,f'{s.n}: {text}')
def fertigen(F,S):
    p=Platine(); p.netz=Bund(); p.pl={n:eine(F,Zusatz(S,n),n,p.netz) for n in PLATINEN}; return None if None in p.pl.values() else p
def eine(F,S,name,bund):
    p=Platine(); Z=zipfile.ZipFile(io.BytesIO(F[f'1_Bestellung/JLCPCB/{name}/gerber_v23.zip'])); N={n.rsplit('-',1)[-1]:Z.read(n) for n in Z.namelist()}
    soll={'F_Cu.gtl','B_Cu.gbl','F_Mask.gts','B_Mask.gbs','F_Paste.gtp','F_Silkscreen.gto','B_Silkscreen.gbo','Edge_Cuts.gm1','PTH.drl','NPTH.drl'}
    if not S(set(N)==soll,f'ZIP enthaelt genau die {len(soll)} noetigen Dateien'+('' if set(N)==soll else f': fehlt {soll-set(N)}, zu viel {set(N)-soll}')): return None
    k=[o[1] for o in gerber(N['Edge_Cuts.gm1'].decode())[0]]; P=[q for s in k for q in ((s[1],s[2]),(s[3],s[4]))]
    p.x0,p.y0=min(x for x,_ in P),min(y for _,y in P); p.x1,p.y1=max(x for x,_ in P),max(y for _,y in P)
    p.flach=[]; yy=sorted({round(y,4) for _,y in P})   # Platine ohne Schlitze und Aussparungen als Rechtecke
    for ya,yb_ in zip(yy,yy[1:]): xs=sorted(s[1] for s in k if abs(s[1]-s[3])<1e-6 and min(s[2],s[4])<(ya+yb_)/2<max(s[2],s[4])); p.flach+=[(u,ya,w,yb_) for u,w in zip(xs[::2],xs[1::2])]
    zu=all(c==2 for c in Counter((round(x,3),round(y,3)) for x,y in P).values())
    m=re.search(rf'\| {name} \| (\d+) × (\d+) mm',F['1_Bestellung/README.md'].decode()); S(zu and abs(p.x1-p.x0-int(m[1]))<.01 and abs(p.y1-p.y0-int(m[2]))<.01,f'Umriss ist geschlossen, {p.x1-p.x0:.0f} x {p.y1-p.y0:.0f} mm wie in der README')
    r=(p.x0,p.y0,p.x1,p.y1); lagen=[lage(N[n],r) for n in('F_Cu.gtl','B_Cu.gbl')]; p.netz=bund; p.name=name
    def insel(l,x,y):
        B,L,_=lagen[l]; i,j=B.px(x,y); v=L[j,i] if 0<=j<B.ny and 0<=i<B.nx else 0; return (name,l,int(v)) if v else None
    p.insel=insel; rohbohr=bohrungen(N['PTH.drl'].decode()); p.npth=[(d,q[0]) for d,*q in bohrungen(N['NPTH.drl'].decode())]; p.loch=[]; blank=[]
    for d,*q in rohbohr:
        a=[insel(l,x+(d/2+.1)*math.cos(w),y+(d/2+.1)*math.sin(w)) for l in(0,1) for x,y in q for w in np.linspace(0,2*math.pi,12,endpoint=False)]
        oben,unten=[v for v in a[:len(a)//2]],a[len(a)//2:]
        if None in oben or None in unten or len(set(oben))>1 or len(set(unten))>1: blank.append((round(q[0][0],2),round(q[0][1],2)))
        for v in a:
            if v: p.netz.join(v,a[0] or v)
        p.loch.append((d,(sum(x for x,_ in q)/len(q),sum(y for _,y in q)/len(q)),a[0] or ('leer',name,len(p.loch)),(max(y for _,y in q)-min(y for _,y in q),max(x for x,_ in q)-min(x for x,_ in q))))
    S(not blank,f'{len(rohbohr)} verkupferte Loecher haben auf beiden Seiten einen vollstaendigen Kupferring'+(f', nicht: {blank}' if blank else ''))
    n=[(round(x),round(y)) for d,(x,y) in p.npth for l in(0,1) for w in np.linspace(0,6.28,16) if insel(l,x+(d/2+.15)*math.cos(w),y+(d/2+.15)*math.sin(w))]; S(not n,f'{len(p.npth)} Befestigungsloecher ohne Kupfer am Rand')
    # Netzliste der Gerber-Datei gegen das echte Kupfer, wie die elektrische Pruefung beim Hersteller
    ni,inn=defaultdict(set),defaultdict(set); ohne=0
    for l,(B,L,obj) in enumerate(lagen):
        for art,d,netz,_ in obj:
            if netz in(None,'') or art=='flaeche' and len(d)<3: continue
            x,y=(d[1],d[2]) if art!='flaeche' else d[0]; v=insel(l,x,y)
            if v is None: ohne+= art!='flaeche'; continue
            w=p.netz.find(v)
            if art!='flaeche': ni[netz].add(w); inn[w].add(netz)
    auf=[n for n in ni if len(ni[n])>1 and n!='N/C']; kurz=[sorted(s) for s in inn.values() if len(s)>1]
    S(not auf,f'{len(set(ni)-{"N/C"})} Netze haengen je in einem Stueck zusammen'+(f', unterbrochen: {auf}' if auf else '')); S(not kurz,'keine Kupferverbindung zwischen verschiedenen Netzen'+(f', Kurzschluss: {kurz}' if kurz else ''))
    rand=[B.a[:,:int((RAND+.15)/RES)].any() or B.a[:int((RAND+.15)/RES)].any() or B.a[:,-int((RAND+.15)/RES):].any() or B.a[-int((RAND+.15)/RES):].any() for B,_,_ in lagen]; S(not any(rand),'kein Kupfer naeher als 0,15 mm am Platinenrand')
    mo,mm=gerber(N['F_Mask.gts'].decode()); M=Bild(*r)
    for art,d,_,_ in mo:
        for f in form(d[0],mm) if art=='blitz' else []:
            if f[0]=='kreis': M.strich(f[1],d[1]+f[2],d[2]+f[3],d[1]+f[2],d[2]+f[3])
            elif f[0]=='strich': M.strich(f[1],d[1]+f[2],d[2]+f[3],d[1]+f[4],d[2]+f[5])
            else: M.viel([(d[1]+x,d[2]+y) for x,y in f[1]])
    p.maske=M; so=gerber(N['F_Silkscreen.gto'].decode())[0]; p.druck=[o[1] for o in so if o[0]=='strich' and o[3]=='D']
    return p

# ---------------------------------------------------------------- Stufe 2
def wert_text(t):
    m=re.match(r'([\d.]+)\s*(uF|nF|k|R)\b',t); return float(m[1])*{'uF':1e-6,'nF':1e-9,'k':1e3,'R':1}[m[2]] if m else None
def bestuecken(F,S,p,D):
    p.teile={}
    for n in PLATINEN: p.teile.update(auflegen(F,Zusatz(S,n),p.pl[n],D))
    rd=F['3_Dokumentation/7_Nachbauen.md'].decode()+F['1_Bestellung/README.md'].decode(); polung(S,p,rd); return p
def auflegen(F,S,p,D):
    ordner=f'1_Bestellung/JLCPCB/{p.name}/'; bom=list(csv.DictReader(io.StringIO(F[ordner+'stueckliste_bom_v23.csv'].decode('utf-8-sig')))); cpl=list(csv.DictReader(io.StringIO(F[ordner+'bestueckung_cpl_v23.csv'].decode('utf-8-sig'))))
    nr={};txt={}
    for z in bom:
        for r in z['Designator'].split(','): nr[r.strip()]=z['JLCPCB Part #'].strip(); txt[r.strip()]=z['Comment']
    lage_={z['Designator'].strip():(float(z['Mid X'].replace('mm','')),-float(z['Mid Y'].replace('mm','')),float(z['Rotation'])%360,z['Layer']) for z in cpl}
    S(set(nr)==set(lage_) and len(lage_)==len(cpl),f'BOM und CPL nennen dieselben {len(cpl)} Teile'); S(all(l[3]=='Top' for l in lage_.values()),'alle Teile auf der Oberseite, wie in der README bestellt')
    fremd=sorted({n for n in nr.values() if n not in D['teile']}); S(not fremd,'alle LCSC-Nummern sind bekannte Teile'+(f', unbekannt: {fremd}' if fremd else ''))
    bad=[]
    for r,n in nr.items():
        t=D['teile'].get(n)
        if not t: continue
        w=wert_text(txt[r])
        if t['art'] in('R','C','ELKO') and (w is None or abs(w/t['wert']-1)>.001) or t['art']=='ELKO' and '63V' not in txt[r] or t['art'] in('DIODE','TVS','SCHALTER') and t['typ'].split('-Z')[0] not in txt[r] or t['art'] in('POTI','FFC','KOMBI','XLR','KLINKE') and t['typ'] not in txt[r]: bad.append(f'{r}: Text "{txt[r]}", {n} ist {t["typ"]}')
        if t['art']!=dict(R='R',C='C',D='D',S='SCHALTER',J=t['art'] if t['art'] in('FFC','KOMBI','XLR','KLINKE') else 'Buchse')[r[0]] and not(t['art']=='ELKO' and r[0]=='C') and not(r[0]=='D' and t['art'] in('DIODE','TVS')) and r[:2]!='RV': bad.append(f'{r} ist {t["art"]}')
    S(not bad,'Wert zur LCSC-Nummer ist der Wert im Text der Stueckliste'+(': '+'; '.join(bad) if bad else ''))
    p.teile={}; schief=[]; masked=[]
    for r in lage_:
        t=D['teile'].get(nr.get(r));
        if not t: continue
        X,Y,w,_=lage_[r]; c,s=math.cos(math.radians(w)),math.sin(math.radians(w)); T=dict(t,ref=r,platine=p.name,x=X,y=Y,dreh=w,ort={},netz={}); a,b=t.get('achse',(0,0)); T['mitte']=(X+a*c-b*s,Y-(a*s+b*c))
        for n,a,b,pw,ph,art in t['pins']:
            x,y=X+a*c-b*s,Y-(a*s+b*c); T['ort'][n]=(x,y)
            if art=='NPTH':
                if not any(math.dist(h[1],(x,y))<.2 for h in p.npth): schief.append(f'{r}: Zapfen {n} trifft kein Loch')
            elif art=='THT':
                q=[h for h in p.loch if math.dist(h[1],(x,y))<(.35 if max(h[3])>.5 else .2) and h[0]>t.get('stift',0)]
                if q: T['netz'][n]=p.netz.find(q[0][2])
                else: schief.append(f'{r} Pin {n} trifft kein Loch')
            else:
                v=[]; mk=0
                for u in np.linspace(-.4,.4,7):
                    for k in np.linspace(-.4,.4,7):
                        a2,b2=a+u*pw,b+k*ph; x2,y2=X+a2*c-b2*s,Y-(a2*s+b2*c); v.append(p.insel(0,x2,y2)); i,j=p.maske.px(x2,y2); mk+=p.maske.a[j,i]
                z,m=Counter(p.netz.find(q) if q else None for q in v).most_common(1)[0]
                if z is None or m<.75*49: schief.append(f'{r} Pin {n} liegt nur zu {100*m//49} % auf einer Kupferflaeche')
                else: T['netz'][n]=z
                if mk<.75*49: masked.append(r)
        p.teile[r if t['art']!='FFC' else f'{r} {p.name}']=T
    S(not schief,f'alle {sum(len(t["pins"]) for t in p.teile.values())} Anschluesse der {len(p.teile)} Teile treffen ihre Loetflaeche oder ihr Loch'+(': '+'; '.join(schief[:4]) if schief else '')); S(not masked,'Loetstopplack ist ueber allen SMD-Anschluessen offen')
    for r,t in p.teile.items():
        for n in t['pins']: t['netz'].setdefault(n[0],('luft',r,n[0]))
    return p.teile
def polung(S,p,rd):
    # README-Text, Aufdruck und Bauteil muessen dieselbe Seite nennen
    R={'links':(-1,0),'rechts':(1,0),'oben':(0,-1),'unten':(0,1)}
    def seite(t,n): dx,dy=t['ort'][n][0]-t['x'],t['ort'][n][1]-t['y']; return ('rechts' if dx>0 else 'links') if abs(dx)>abs(dy) else ('unten' if dy>0 else 'oben')
    m=re.search(r'Plus bei (C\d) und (C\d) (\w+), bei (C\d) und (C\d) (\w+)\.',rd); q=re.search(r'Balken auf dem Elko ist Minus\. Er muss bei (C\d) und (C\d) (\w+) und bei (C\d) und (C\d) (\w+) liegen',rd)
    for r,plus,minus in((m[1],m[3],q[3]),(m[2],m[3],q[3]),(m[4],m[6],q[6]),(m[5],m[6],q[6])):
        t=p.teile.get(r)
        if not t or t['art']!='ELKO': S(False,f'{r} ist kein Elko'); continue
        druck=p.pl[t['platine']].druck; a,b=seite(t,t['plus']),seite(t,'2'); S(a==plus and b==minus,f'{r}: Plus liegt {a}, Minus (Balken) {b}, README sagt {plus} und {minus}')
        kreuz=[((x0+x1)/2,(y0+y1)/2) for d,x0,y0,x1,y1 in druck if abs(y1-y0)<.01 and .4<abs(x1-x0)<1.2 for d2,u0,v0,u1,v1 in druck if abs(u1-u0)<.01 and .4<abs(v1-v0)<1.2 and abs(u0-(x0+x1)/2)<.1 and abs((v0+v1)/2-y0)<.1]
        k=min(kreuz,key=lambda k:math.dist(k,(t['x'],t['y'])),default=(1e9,0)); e=R[a]; S(math.dist(k,(t['x'],t['y']))<5 and (k[0]-t['x'])*e[0]+(k[1]-t['y'])*e[1]>1.5,f'{r}: Zeichen "+" auf der Platine steht auf der Plus-Seite des Teils')
    for r,t in sorted(p.teile.items()):
        if t['art']!='DIODE': continue
        druck=p.pl[t['platine']].druck; kx,ky=t['ort'][t['kathode']]; ex,ey=(kx-t['x'])/2.4,(ky-t['y'])/2.4
        def quer(v): return any(abs(((x0+x1)/2-t['x'])*ex+((y0+y1)/2-t['y'])*ey-v*3.6)<.6 and abs(((x0+x1)/2-t['x'])*ey)+abs(((y0+y1)/2-t['y'])*ex)<1.6 and abs((x1-x0)*ey)+abs((y1-y0)*ex)>1 for _,x0,y0,x1,y1 in druck)
        S(quer(1) and not quer(-1),f'{r}: Strich (Kathode) liegt {seite(t,t["kathode"])}, die Markierung auf der Platine auch')

# ---------------------------------------------------------------- Stufe 3
def tabelle(md,kopf):
    """Zeilen der Markdown-Tabelle, deren Kopf den Text enthaelt"""
    z=md.splitlines(); i=next((i for i,l in enumerate(z) if l.startswith('|') and kopf in l),None)
    if i is None: return []
    f=lambda l:[c.strip() for c in l.strip().strip('|').split('|')]; h=f(z[i]); o=[]
    for l in z[i+2:]:
        if not l.startswith('|'): break
        o.append(dict(zip(h,f(l))))
    return o
def lesen(p,D):
    """liest Buchstaben des Bestueckungsdrucks: Liste (Wort, x, y) und Zeichen"""
    seg=[s for s in p.druck if abs(s[0]-.15)<.001]; B=Bund(); ends=defaultdict(list)
    for i,s in enumerate(seg): ends[(round(s[1],3),round(s[2],3))].append(i); ends[(round(s[3],3),round(s[4],3))].append(i); B.find(i)
    for v in ends.values():
        for j in v[1:]: B.join(v[0],j)
    def punkte(l): return np.concatenate([np.stack([np.linspace(seg[i][1],seg[i][3],max(2,int(math.dist(seg[i][1:3],seg[i][3:5])/.05)+1)),np.linspace(seg[i][2],seg[i][4],max(2,int(math.dist(seg[i][1:3],seg[i][3:5])/.05)+1))],1) for i in l])
    g=defaultdict(list)
    for i in range(len(seg)): g[B.find(i)].append(i)
    g=[punkte(l) for l in g.values()]; n=len(g); C=Bund(); bb=[(*q.min(0),*q.max(0)) for q in g]
    for i in range(n):
        C.find(i)
        for j in range(i):
            if bb[i][0]<bb[j][2]+.08 and bb[j][0]<bb[i][2]+.08 and bb[i][1]<bb[j][3]+.08 and bb[j][1]<bb[i][3]+.08 and (((g[i][:,None]-g[j][None])**2).sum(2)<.08**2).any(): C.join(i,j)
    z=defaultdict(list)
    for i in range(n): z[C.find(i)].append(g[i])
    zeichen=[]
    for l in z.values():
        q=np.concatenate(l); a,b=q.min(0),q.max(0); h=b[1]-a[1]
        if h>.7: zeichen.append((a[0],b[0],a[1],b[1],np.stack([(q[:,0]-(a[0]+b[0])/2)/h,(b[1]-q[:,1])/h],1)))
    V={}
    for k,st in D['buchstaben'].items():
        if k=='_': continue
        q=np.concatenate([np.stack([np.linspace(a[0],b[0],12),np.linspace(a[1],b[1],12)],1) for s in st for a,b in zip(s,s[1:])]); q[:,0]-=(q[:,0].min()+q[:,0].max())/2; V[k]=q
    def abstand(q,k): d=np.sqrt(((q[:,None]-V[k][None])**2).sum(2)); return (d.min(0).mean()+d.min(1).mean())/2
    zeichen.sort(key=lambda c:(round(c[3],1),c[0])); worte=[]; akt=[]
    for c in zeichen+[None]:
        if akt and c is not None and abs(c[3]-akt[-1][3])<.12 and abs(c[2]-akt[-1][2])<.12 and 0<c[0]-akt[-1][1]<.55*(c[3]-c[2]): akt.append(c); continue
        if akt: worte.append(akt)
        akt=[c]
    o=[]
    for w in worte:
        for name in(*NAMEN,'LEFT','RIGHT'):
            if len(name)==len(w):
                e=[abstand(c[4],b) for c,b in zip(w,name)]
                if np.mean(e)<.055 and max(e)<.1: o.append((np.mean(e),name,(w[0][0]+w[-1][1])/2,(w[0][2]+w[0][3])/2))
    return sorted(o)
NAMEN=('INPUT','RETURN','SEND','OUTPUT')
def richtung(t):
    """Seite, zu der sich Buchse oder Kabelstecker oeffnet, auf der Platine (x rechts, y unten)"""
    a,b=t['oeffnung']; w=math.radians(t['dreh']); c,s=round(math.cos(w)),round(math.sin(w)); return a*c-b*s,-(a*s+b*c)
def mund(t):
    """Mitte der Auflageflaeche einer Buchse auf der Platine"""
    a,b=t['flansch']; w=math.radians(t['dreh']); c,s=math.cos(w),math.sin(w); return t['x']+a*c-b*s,t['y']-(a*s+b*c)
def quer(p,name,x):
    """x auf der Platine -> Abstand von der Mitte der Box, von vorn gesehen. Die Buchsenplatine zeigt nach hinten"""
    q=p.pl[name]; return (x-(q.x0+q.x1)/2)*(1 if name==PLATINEN[0] else -1)
def verbinden(F,S,p,D):
    rd=F['3_Dokumentation/7_Nachbauen.md'].decode(); best=F['1_Bestellung/README.md'].decode(); p.b=copy.deepcopy(p.netz); B=p.b; worte={n:lesen(q,D) for n,q in p.pl.items()}; ka=D['kabel']
    # Folienkabel: 1:1, nicht verdreht. Verbunden wird, was sich in der Box gegenueberliegt
    m=re.search(r'\| (\d) \| Folienkabel[^|]*\|[^|]*\*\*(\d+)\*\*: (\d+) Adern[^|]*?(\d+) mm lang, Kontakte an beiden Enden auf (derselben|verschiedenen) Seite',best); S(m and int(m[1])==2 and m[2]==ka['typ'] and int(m[3])==ka['adern'] and int(m[4])==ka['laenge'] and (m[5]=='derselben')==(ka['kontakte']=='gleiche Seite') and re.search(rf'(?m)^.*{ka["typ"]}.*$',F['1_Bestellung/Mouser/einkaufsliste.csv'].decode()),f'Bestellanleitung und Einkaufsliste nennen 2 Folienkabel {ka["typ"]}, wie beim Hersteller beschrieben')
    ff={}; T=[(q['platine'],r.split()[0],q) for r,q in p.teile.items() if q['art']=='FFC']
    for n,r,t in T:
        w=min(((math.dist((t['x'],t['y']),(a,b)),wort) for _,wort,a,b in worte[n] if wort in('LEFT','RIGHT')),default=(99,'?')); ff[n,w[1] if w[0]<4 else '?']=(r,t)
    if not S(set(ff)=={(n,w) for n in PLATINEN for w in('LEFT','RIGHT')},'Aufdruck gelesen: auf jeder Platine ein Kabelstecker LEFT und einer RIGHT'): return None
    S(all(f'{ff[n,w][0]} ({w})' in rd for n in PLATINEN for w in('LEFT','RIGHT')) and 'Die blanken Kontakte am Kabelende zeigen zur Platine' in rd and all(t['kontakt']=='Platine' for _,_,t in T),'Anleitung nennt dieselben Stecker, die Kontakte zeigen zur Platine, wie es der Stecker verlangt')
    for w in('LEFT','RIGHT'):
        a,b=(ff[n,w][1] for n in PLATINEN); ra,rb=richtung(a),richtung(b); gerade=ra[0]==rb[0]==0 and abs(quer(p,PLATINEN[0],a['x'])-quer(p,PLATINEN[1],b['x']))<1
        gleich=ra==rb   # die Platinen sehen in entgegengesetzte Richtungen: Kontakte liegen genau dann beide auf der Platinenseite, wenn sich beide Stecker zur selben Seite oeffnen und das Kabel sie auf derselben Seite hat
        kontakt=gerade and gleich==(ka['kontakte']=='gleiche Seite'); n=0
        for i in a['ort']:
            for j in b['ort']:
                if not i.isdigit() or not j.isdigit() or not kontakt: continue
                if abs(quer(p,PLATINEN[0],a['ort'][i][0])-quer(p,PLATINEN[1],b['ort'][j][0])-quer(p,PLATINEN[0],a['x'])+quer(p,PLATINEN[1],b['x']))<.1: B.join(a['netz'][i],b['netz'][j]); n+=1
        S(kontakt and n==ka['adern'],f'Kabel {w}: {n} von {ka["adern"]} Adern haben an beiden Enden Kontakt'+('' if kontakt else ', die blanken Seiten passen nicht zu den Steckern'))
    # Buchsen: Name aus dem Aufdruck am Platinenrand
    p.bu={}
    for r,t in p.teile.items():
        if t['art'] not in D['buchsen']: continue
        w=min(((math.dist(mund(t),(a,b)),wort) for _,wort,a,b in worte[t['platine']] if wort in NAMEN),default=(99,'?')); p.bu.setdefault((w[1] if w[0]<6 else '?',t['art']),[]).append(r)
    soll={(n,a) for n in('INPUT','RETURN') for a in('KOMBI',)}|{(n,a) for n in('SEND','OUTPUT') for a in('XLR','KLINKE')}
    if not S(set(p.bu)==soll and all(len(v)==1 for v in p.bu.values()),'Aufdruck gelesen: INPUT und RETURN sind Kombibuchsen, SEND und OUTPUT je XLR und Klinke'): return None
    f=B.find
    for (n,art),(r,) in p.bu.items():
        t=p.teile[r]
        for bed in('Masse','Ton +','Ton −'):
            for a in('XLR','KLINKE') if art=='KOMBI' else(art,): B.join((n,a,D['norm'][a][bed]),t['netz'][D['norm'][a][bed]])
    N={(n,c):f((n,'XLR',c)) for n in NAMEN for c in '123'}
    S(all(f((n,'XLR',a))==f((n,'KLINKE',b)) for n in NAMEN for a,b in zip('123','STR')),'an jeder der vier Buchsen fuehren XLR und Klinke dasselbe Signal')
    los=[f'{r} {c}' for v in p.bu.values() for r in v for c,k in p.teile[r]['netz'].items() if c in('TN','RN','SN') and f(k) in N.values()]; S(not los,'Schaltkontakte TN, RN, SN sind nirgends angeschlossen'+(f': {los}' if los else ''))
    S(N['INPUT','1']==N['OUTPUT','1'] and N['SEND','1']==N['RETURN','1'] and N['INPUT','1']!=N['SEND','1'],'zwei getrennte Massen: INPUT mit OUTPUT, SEND mit RETURN')
    G={n:f(p.teile[p.bu[n,a][0]]['netz']['G']) for n,a in soll if a!='KLINKE'}; S(all(G[n]==N[n,'1'] for n in('INPUT','OUTPUT')) and all(G[n] not in N.values() for n in('SEND','RETURN')),'Gehaeusekontakt G: bei INPUT und OUTPUT an Masse, bei SEND und RETURN frei')
    S(len(set(N.values()))==10,'alle uebrigen Buchsenkontakte sind auf dem Kupfer getrennt')
    d=[(f(t['netz'][{'1':'2','2':'1'}[t['kathode']]]),f(t['netz'][t['kathode']])) for t in p.teile.values() if t['art']=='DIODE']
    def kette(a,b,n=0,weg=()):
        if a==b: return [n]
        return [x for i,(u,v) in enumerate(d) if u==a and i not in weg for x in kette(v,b,n+1,weg+(i,))]
    a,b=N['INPUT','1'],N['SEND','1']; S(kette(a,b)==[2] and kette(b,a)==[2],'zwischen den Massen liegen in jeder Richtung genau zwei Dioden in Reihe')
    p.N=N; h=[h for h in p.pl[PLATINEN[0]].loch if abs(h[0]-2.9)<.01]; p.chassis=h[0] if len(h)==1 else None
    S(p.chassis and f(p.chassis[2])==a,'Schraubloch H1 (Metall-Abstandshalter) verbindet Masse von INPUT mit dem Gehaeuse')
    return p

# ---------------------------------------------------------------- Rechenkern: Netzwerk aus R, C, Quellen, Dioden
class Kreis:
    def __init__(s,p,stell,fine,tol=None):
        """Box in einer Schalterstellung. stell: {'INPUT':'0 dB',...}, fine: Drehweg 0..100 % nach rechts"""
        s.B=Bund(p.b); s.R,s.C,s.V,s.G,s.D=[],[],[],[],[]; s.stell=dict(stell); tol=tol or {}
        for r,t in p.teile.items():
            f=lambda n:s.B.find(t['netz'][n]); k=1+tol.get(r,0)
            if t['art']=='R': s.R.append((f('1'),f('2'),t['wert']*k))
            elif t['art'] in('C','ELKO'): s.C.append((f('1'),f('2'),t['wert']*k,r))
            elif t['art']=='DIODE': s.D.append(('d',f({'1':'2','2':'1'}[t['kathode']]),f(t['kathode']),r))
            elif t['art']=='TVS': s.D.append(('t',f('1'),f('2'),r))
            elif t['art']=='POTI':
                x,y=zip(*t['kurve']); a=np.interp(fine,x,y)/100; s.R+= [(f('1'),f('2'),t['rest']+a*t['wert']*k),(f('2'),f('3'),t['rest']+(1-a)*t['wert']*k)]
        for fkt,label in stell.items():
            r,d=p.hebel[fkt][label]; t=p.teile[r]
            for a,m,b in t['pole']: s.B.join(t['netz'][m],t['netz'][gegen(t,a,m,b,d)])
        s.nullp=None
    def n(s,*k): return s.B.find(k[0] if len(k)==1 else k)
    def bau(s,erde):
        """Leitwert- und Kapazitaetsmatrix, Knotennummern"""
        f=s.B.find; e=f(erde); K={}
        for l in(s.R,s.C,s.V,s.G): 
            for x in l:
                for a in(x[:2] if l is not s.G else (*x[:2],*x[4:6])): a=f(a); a!=e and K.setdefault(a,len(K))
        for x in s.D:
            for a in x[1:3]: a=f(a); a!=e and K.setdefault(a,len(K))
        n=len(K); G=np.eye(n)*1e-10; C=np.zeros((n,n)); s.K,s.e=K,e; kan=max([v[3] for v in s.V],default=0)+1; Q=np.zeros((n,kan)); I=lambda a:K.get(f(a),-1)
        def stempel(M,a,b,g):
            a,b=I(a),I(b)
            if a>=0: M[a,a]+=g
            if b>=0: M[b,b]+=g
            if a>=0 and b>=0: M[a,b]-=g; M[b,a]-=g
        for a,b,r in s.R: stempel(G,a,b,1/r)
        for a,b,c,_ in s.C: stempel(C,a,b,c)
        for a,b,r,k,v in s.V:
            stempel(G,a,b,1/r); 
            if I(a)>=0: Q[I(a),k]+=v/r
            if I(b)>=0: Q[I(b),k]-=v/r
        for a,b,r,g,c,d in s.G:
            stempel(G,a,b,1/r)
            for x,vz in((a,-1),(b,1)):
                for y,w in((c,1),(d,-1)):
                    if I(x)>=0 and I(y)>=0: G[I(x),I(y)]+=vz*w*g/r
        s.I=I; return G,C,Q
    def zeile(s,paare):
        o=np.zeros((len(paare),len(s.K)))
        for i,(a,b) in enumerate(paare):
            if s.I(a)>=0: o[i,s.I(a)]+=1
            if s.I(b)>=0: o[i,s.I(b)]-=1
        return o
    def ac(s,erde,paare,freq):
        G,C,Q=s.bau(erde); return s.zeile(paare)@np.linalg.solve(G+2j*np.pi*np.asarray(freq,float)[:,None,None]*C,np.broadcast_to(Q,(len(freq),*Q.shape)))   # [f, Paar, Kanal]
    def ohm(s,a,b):
        """Multimeter: Gleichstrom, Elkos sperren, Dioden sperren bei kleiner Messspannung"""
        a,b=s.n(a),s.n(b)
        if a==b: return 0.
        c,s.C,v,s.V=s.C,[],s.V,[(a,b,1e6,0,1.)]
        G,_,Q=s.bau(b); s.C,s.V=c,v; u=(s.zeile([(a,b)])@np.linalg.solve(G,Q))[0,0]; return u/((1-u)/1e6) if u<1-1e-9 else 1e12
def gegen(t,a,m,b,d):
    """Hebel nach Richtung d (x rechts, y unten) verbindet die Mitte mit dem gegenueberliegenden Stift"""
    M=t['ort'][m]; g=lambda q:(t['ort'][q][0]-M[0])*d[0]+(t['ort'][q][1]-M[1])*d[1]; return a if g(a)<g(b) else b

# ---------------------------------------------------------------- Stufe 4
@gemerkt
def stl(b):
    n=int.from_bytes(b[80:84],'little'); assert len(b)==84+50*n,'STL beschaedigt'; return np.frombuffer(b[84:],np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),n)['v'].astype(float)
def schnitt(V,k,h):
    """Schnitt der Dreiecke mit der Ebene Achse k = h: geschlossene Linien"""
    d=V[:,:,k]-h; m=(d.min(1)<0)&(d.max(1)>0); o=[i for i in range(3) if i!=k]; nb=defaultdict(list); P={}
    for T,e in zip(V[m],d[m]):
        q=[]
        for i in range(3):
            j=(i+1)%3
            if e[i]*e[j]<0: q.append(tuple((T[i]+(T[j]-T[i])*e[i]/(e[i]-e[j]))[o]))
        if len(q)==2:
            a,b=[(round(x*200),round(y*200)) for x,y in q]
            if a!=b: P[a],P[b]=q; nb[a].append(b); nb[b].append(a)
    L=[]; frei=set(nb)
    while frei:
        a=frei.pop(); l=[a]; st=[a]
        while st:
            for c in nb[st.pop()]:
                if c in frei: frei.discard(c); l.append(c); st.append(c)
        L.append(np.array([P[c] for c in l]))
    return L
def kreise(L):
    o=[]
    for q in L:
        m=(q.min(0)+q.max(0))/2; r=np.hypot(*(q-m).T)
        if len(q)>7 and r.max()-r.min()<.15: o.append((*m,r.mean()))
    return o
def loecher(L):
    """wie kreise, findet auch ein rundes Loch mit angesetztem Schlitz"""
    o=[]; u=np.random.default_rng(3)
    for q in L:
        if len(q)<12: continue
        gut=(0,None)
        for _ in range(300):
            a,b,c=q[u.choice(len(q),3,replace=False)]; M=2*np.array([b-a,c-a])
            if abs(np.linalg.det(M))<1e-3: continue
            m=np.linalg.solve(M,[b@b-a@a,c@c-a@a]); r=math.dist(m,a); n=(abs(np.hypot(*(q-m).T)-r)<.05).sum()
            if r<20 and n>gut[0]: gut=(n,(*m,r))
        if gut[0]>.6*len(q): o.append(gut[1])
    return o
def schrift(b):
    w=ET.fromstring(b.decode()); o=[]
    for t in w.iter('{http://www.w3.org/2000/svg}text'):
        if not t.get('transform'): o.append((t.text.strip(),float(t.get('x')),float(t.get('y'))-.36*float(t.get('font-size'))))
    return o,w
NORM=dict(INPUT='0 dB',QUELLE='DRY',SEND='ON',COARSE='0 dB')
def messbox(p,st,fine,rq=150,last=3000):
    """einfacher Messaufbau: Kanal 0 an INPUT, Kanal 1 an RETURN, Last an SEND und OUTPUT"""
    k=Kreis(p,st,fine); N=p.N
    for i,n in enumerate(('INPUT','RETURN')): k.V.append((N[n,'2'],N[n,'3'],rq,i,1.))
    for n in('SEND','OUTPUT'): k.R.append((N[n,'2'],N[n,'3'],last))
    return k.ac(N['INPUT','1'],[(N['OUTPUT','2'],N['OUTPUT','3']),(N['SEND','2'],N['SEND','3'])],[1000])[0]
def gehaeuse(F,S,p,D):
    V=stl(F['2_Quelldateien/Gehaeuse/gehaeuse.stl']); L=stl(F['2_Quelldateien/Gehaeuse/deckel.stl']); A=np.concatenate([V,L]).reshape(-1,3); T=A.max(0)-A.min(0)
    m=re.search(r'Gehäuse ist (\d+) × (\d+) × (\d+) mm',F['3_Dokumentation/4_Gehaeuse.md'].decode()); S(np.allclose(T,[int(m[1]),int(m[3]),int(m[2])],atol=.05),f'STL-Teile ergeben {T[0]:.0f} x {T[2]:.0f} x {T[1]:.0f} mm wie in der README')
    ps,pb=(p.pl[n] for n in PLATINEN); w_=float(re.search(r'Dicke \*\*([\d,]+) mm',F['1_Bestellung/README.md'].decode())[1].replace(',','.')); lp=float(re.search(r'Abstandshalter sind \*\*([\d,]+) mm lang',F['3_Dokumentation/4_Gehaeuse.md'].decode())[1].replace(',','.')); mi=w_/2+.013; tp=w_+lp*.7+.013   # Blechdicke, Pfostenlaenge, Schnitt mitten im Blech und durch die Gewinde der Pfosten
    B,H,Tf=T[0],T[2],T[1]; vorne=kreise(schnitt(V,1,mi)); oben=loecher(schnitt(L,2,H-mi))+[c for c in kreise(schnitt(L,2,H-mi)) if c[2]<4]; unten=kreise(schnitt(V,2,mi)); pf=[c for c in kreise(schnitt(V,1,tp)) if 2<c[2]<3]
    lo=[q for _,q in ps.npth]+[p.chassis[1]]; ok=len(pf)==4
    if ok:
        q=np.array([(x-ps.x0,-(y-ps.y0)) for x,y in lo]); z=np.array([c[:2] for c in pf]); v=z.mean(0)-q.mean(0); rest=[min(np.hypot(*(z-(a+v)).T)) for a in q]; ok=max(rest)<.2
    if not S(ok,'die vier Schraubpfosten im Gehaeuse liegen genau hinter den vier Loechern der Schalterplatine'+(f' (groesste Abweichung {max(rest):.2f} mm)' if len(pf)==4 else '')): return None
    bx=lambda x,y:(x-ps.x0+v[0],-(y-ps.y0)+v[1])   # Platine (Bauteile nach vorn) -> Gehaeuse x, z
    P=V.reshape(-1,3); y0=max(P[np.hypot(P[:,0]-c[0],P[:,2]-c[1])<2.6][:,1].max() for c in pf); p.y0b=y0
    kern=[c for c in kreise(schnitt(V,1,tp)) if c[2]<1.3]; S(len(kern)==4 and all(.95<=c[2]<=1.1 for c in kern),'Kernloecher der Pfosten 2,0 bis 2,2 mm fuer Schrauben M2,5')
    # Buchsenplatine: wird von den Buchsen gehalten, ihre Lage folgt aus den Loechern
    kl=[(c,'XLR' if c[2]>9 else 'KLINKE') for c in unten if c[2]>4]; ko=[(c,'KOMBI') for c in oben if c[2]>9]; ist=sorted(k for _,k in kl+ko)
    if not S(ist==['KLINKE']*2+['KOMBI']*2+['XLR']*2,'oben 2 Loecher fuer Kombibuchsen, unten 2 fuer XLR und 2 fuer Klinke'): return None
    bt=[p.teile[r] for v_ in p.bu.values() for r in v_]; S(all(richtung(t)==((0,-1) if t['art']=='KOMBI' else (0,1)) for t in bt),'Kombibuchsen oeffnen sich nach oben, XLR und Klinken nach unten')
    mx=np.mean([c[0] for c,_ in kl+ko])-np.mean([quer(p,t['platine'],mund(t)[0]) for t in bt]); px=lambda t:quer(p,t['platine'],mund(t)[0])+mx; zw=[H-w_-(-mund(t)[1]) if t['art']=='KOMBI' else w_-(-mund(t)[1]) for t in bt]; mz=np.mean(zw); wahl=[min(((c,a) for c,a in kl+ko if a==t['art']),key=lambda k:abs(k[0][0]-px(t)))[0] for t in bt]; tief=[c[1]-t['achshoehe'] for t,c in zip(bt,wahl)]; yb=np.mean(tief); p.passt={r:c for v_ in p.bu.values() for r in v_ for t,c in zip(bt,wahl) if p.teile[r] is t}
    ab=[max(abs(c[0]-px(t)),abs(z-mz),abs(y-yb)) for t,c,z,y in zip(bt,wahl,zw,tief)]; S(max(ab)<.2 and len({c[:2] for c in wahl})==6,f'alle sechs Buchsen der Buchsenplatine sitzen zugleich in ihren Loechern und liegen am Blech an (groesste Abweichung {max(ab):.2f} mm)')
    y2=yb-1.6; bb=lambda x,y:(quer(p,PLATINEN[1],x)+mx,mz-y); st_=max(D['buchsen'][t['art']]['stift'] for t in bt); S(y2-(st_-1.6)-(y0+1.6)>2,f'Buchsenplatine liegt {y2-y0-1.6:.1f} mm hinter der Schalterplatine, ihre Loetstifte lassen {y2-(st_-1.6)-(y0+1.6):.1f} mm frei')
    for name,yy,re_ in((PLATINEN[0],y0+.8,[(bx(u,z),bx(w,y)) for u,y,w,z in ps.flach]),(PLATINEN[1],yb-.8,[(bb(w,z),bb(u,y)) for u,y,w,z in pb.flach])):
        rd_=[]
        for q in schnitt(np.concatenate([V,L]),1,yy): q=np.vstack([q,q[:1]]); rd_+=[q[k]+(q[k+1]-q[k])*t_ for k in range(len(q)-1) for t_ in np.linspace(0,1,60)]
        rd_=np.array(rd_); luft=9e9
        for a,b in re_: dx=np.maximum(a[0]-rd_[:,0],rd_[:,0]-b[0]); dz=np.maximum(a[1]-rd_[:,1],rd_[:,1]-b[1]); luft=min(luft,np.where((dx>0)&(dz>0),np.hypot(dx,dz),np.maximum(dx,dz)).min())
        S(luft>=.3,f'{name} passt zwischen die Waende, kleinste Luft {luft:.1f} mm')
    # Bedienelemente
    bed={r:t for r,t in p.teile.items() if t['art'] in('SCHALTER','POTI')}; p.vorn={}
    vl=[c for c in vorne if c[2]>2.3]; S(len(vl)==len(bed)==5,f'Front hat {len(vl)} Loecher fuer {len(bed)} Bedienelemente')
    for r,t in bed.items():
        x,z=bx(*t['mitte']); p.vorn[r]=(x,H-z); c=min(vl,key=lambda c:math.dist(c[:2],(x,z)),default=(99,99,0)); ab=math.dist(c[:2],(x,z))
        if t['art']=='SCHALTER':
            w=math.radians(t['hebel_winkel']/2); br=2*((t['hebel_laenge']-t['hebel_d']/2+t['hebel_dreh'])*math.sin(w)+t['hebel_d']/2); sp=y0-t['gehaeuse_hoehe']-t['buchse_laenge']
            S(ab<.2 and 2*c[2]>=max(br,t['buchse_d'])+2*ab+.3 and abs(sp)<.3,f'{r}: Hebel mitten im Loch (Versatz {ab:.2f} mm), Loch {2*c[2]:.1f} mm, noetig {br:.1f}, Huelse schliesst mit der Front ab ({sp:+.1f} mm)')
        else:
            sch=y0-t['schulter']; aus=t['achse_l']-sch; kn=D['knopf']; nah=min(math.dist((x,z),bx(*u['mitte'])) for q,u in bed.items() if q!=r)
            S(ab<.2 and 2*c[2]>=t['gewinde_d']+.5 and sch>2 and aus>=6 and kn['d']>2*c[2]+1 and nah-kn['d']/2-3>2,f'{r}: Achse mitten im Loch (Versatz {ab:.2f} mm), steht {aus:.1f} mm heraus, Knopf verdeckt das Loch und laesst {nah-kn["d"]/2:.1f} mm bis zum naechsten Hebel')
    hoch=[r for r,t in p.teile.items() if t['platine']==PLATINEN[0] and t.get('hoehe',0)>y0-w_-1]; S(not hoch,'alle flachen Teile haben mindestens 1 mm Luft zur Front')
    eng=[r for r,t in p.teile.items() if t['art']=='ELKO' for q in lo if math.hypot(max(abs(q[0]-t['x'])-3.3,0),max(abs(q[1]-t['y'])-3.3,0))<2.6]; S(not eng,'Pfosten (5 mm) beruehren keinen Elko')
    # Buchsen
    p.buchse={}
    tx={'oben':schrift(F['2_Quelldateien/Gehaeuse/beschriftung/oben.svg'])[0],'unten':schrift(F['2_Quelldateien/Gehaeuse/beschriftung/unten.svg'])[0]}; koerper=[]; linien=[[float(x) for x in re.findall(r'[MLH]([\d.]+)',e.get('d'))] for e in schrift(F['2_Quelldateien/Gehaeuse/beschriftung/unten.svg'])[1].iter('{http://www.w3.org/2000/svg}path')]
    for (c,art),fl,klein in [(k,'unten',unten) for k in kl]+[(k,'oben',oben) for k in ko]:
        w=[(math.hypot(x-c[0],0),n) for n,x,y in tx[fl] if n in NAMEN]; w=min(w,default=(99,'?')); g=D['buchsen'][art]; sl=[min((math.dist((c[0]+a,c[1]+b),q[:2]) for q in klein if 1.4<q[2]<2),default=99) for a,b in g['schrauben']]
        innen=next((n for (n,a),(r,) in p.bu.items() if a==art and p.passt[r]==c),'?')
        if art=='KLINKE':   # die Aufschrift steht bei der XLR-Buchse, eine gedruckte Linie fuehrt weiter zur Klinke
            nx=lambda n:next(x for m_,x,y in tx[fl] if m_==n); w=next(((0,n) for q in linien for n in('SEND','OUTPUT') if min(abs(x-c[0]) for x in q)<1 and min(abs(x-nx(n)) for x in q)<1),w)
        S(w[0]<1 and w[1]==innen and 2*c[2]>=g['loch_min'] and max(sl,default=0)<.25,f'{fl}, {c[0]:.0f} mm von links: {art} {g["typ"]} heisst aussen {w[1]}, auf der Platine {innen}, Loch {2*c[2]:.1f} mm (mindestens {g["loch_min"]}), Schraubloecher passen'); p.buchse[w[1],art]=c
        auf=(H-w_ if g['auflage']=='innen' else H) if fl=='oben' else (w_ if g['auflage']=='innen' else 0); vz=1 if fl=='oben' else -1; Q=[]
        for a,b,e,f,u,o in g['huelle']: Q.append(('q',c[0]+a,c[0]+b,c[1]+e,c[1]+f,*sorted((auf+vz*u,auf+vz*o))))
        for r_,u,o in g['zylinder']: Q.append(('z',c[0]-r_,c[0]+r_,c[1]-r_,c[1]+r_,*sorted((auf+vz*u,auf+vz*o))))
        w0=auf+vz*(max(h[5] for h in g['huelle'])+.5); st=('z',c[0]-g['stecker_d']/2,c[0]+g['stecker_d']/2,c[1]-g['stecker_d']/2,c[1]+g['stecker_d']/2,*sorted((w0,w0+vz*60))); koerper.append((f'{art} {w[1]}',Q,st))
    koerper.append((PLATINEN[0],[('q',bx(u,0)[0],bx(w,0)[0],y0,y0+1.6+2,bx(0,z)[1],bx(0,y)[1]) for u,y,w,z in ps.flach],None))
    koerper.append((PLATINEN[1],[('q',bb(w,0)[0],bb(u,0)[0],y2,yb,bb(0,z)[1],bb(0,y)[1]) for u,y,w,z in pb.flach],None))
    u=np.random.default_rng(1); ALL=np.concatenate([V,L]); fl_=np.linalg.norm(np.cross(ALL[:,1]-ALL[:,0],ALL[:,2]-ALL[:,0]),axis=1)/2; i=u.choice(len(ALL),200000,p=fl_/fl_.sum()); r1,r2=np.sqrt(u.random((2,200000)))*[[1],[1]]; r2=r2**2; X=ALL[i,0]*(1-r1)[:,None]+ALL[i,1]*(r1*(1-r2))[:,None]+ALL[i,2]*(r1*r2)[:,None]
    def steckt(q,rand=.15):
        t,a,b,c,d,e,f=q; m=(X[:,0]>a+rand)&(X[:,0]<b-rand)&(X[:,1]>c+rand)&(X[:,1]<d-rand)&(X[:,2]>e+rand)&(X[:,2]<f-rand)
        if t=='z': m&=np.hypot(X[:,0]-(a+b)/2,X[:,1]-(c+d)/2)<(b-a)/2-rand
        return m.any()
    def treff(p_,q): return all(p_[1+2*i]<q[2+2*i]-.05 and q[1+2*i]<p_[2+2*i]-.05 for i in range(3)) and not(p_[0]==q[0]=='z' and math.dist(((p_[1]+p_[2])/2,(p_[3]+p_[4])/2),((q[1]+q[2])/2,(q[3]+q[4])/2))>=(p_[2]-p_[1]+q[2]-q[1])/2)
    w=[n for n,Q,_ in koerper for q in Q if steckt(q)]; S(not w,'Buchsen und Platinen stecken nirgends in Wand, Pfosten oder Deckel'+(f': {sorted(set(w))}' if w else ''))
    w=[(a[0],b[0]) for i,a in enumerate(koerper) for b in koerper[:i] if any(treff(q,r) for q in a[1] for r in b[1])]; S(not w,'Buchsen und Platinen beruehren sich nicht'+(f': {w}' if w else ''))
    w=[(a[0],b[0]) for a in koerper if a[2] for b in koerper if b is not a and (any(treff(a[2],r) for r in b[1]) or b[2] and treff(a[2],b[2]))]+[a[0] for a in koerper if a[2] and steckt(a[2])]; S(not w,'an jede Buchse kommt ein Stecker heran, auch wenn alle anderen stecken'+(f': {w}' if w else ''))
    # Beschriftung gegen Funktion
    t,_=schrift(F['2_Quelldateien/Gehaeuse/beschriftung/vorne.svg']); wo=p.vorn; schalter=[r for r in wo if bed[r]['art']=='SCHALTER']; poti=[r for r in wo if bed[r]['art']=='POTI'][0]
    nah=lambda x,y,L_:min(L_,key=lambda r:math.dist(wo[r],(x,y))); titel={}
    for n,f_ in(('INPUT','INPUT'),('COARSE','COARSE'),('SEND','SEND')):
        q=[(x,y) for a,x,y in t if a==n]; titel[f_]=nah(*q[0],schalter) if len(q)==1 else None
    q=[(x,y) for a,x,y in t if a in('DRY','WET')]; titel['QUELLE']=nah(*q[0],schalter) if len(q)==2 else None; fine=[(x,y) for a,x,y in t if a=='FINE']
    if not S(None not in titel.values() and len(set(titel.values()))==4 and fine and nah(*fine[0],list(wo))==poti,'jeder Schalter und FINE hat genau eine Ueberschrift, naechstliegend: '+', '.join(f'{a} = {b}' for a,b in titel.items())): return None
    p.hebel={}; voll=True; paar={'INPUT':('0 dB',MINUS+'34 dB'),'COARSE':('0 dB',MINUS+'20 dB'),'SEND':('ON','OFF'),'QUELLE':('DRY','WET')}
    for f_,r in titel.items():
        tt=bed[r]; ax=(tt['ort']['3'][0]-tt['ort']['1'][0],tt['ort']['3'][1]-tt['ort']['1'][1]); l=math.hypot(*ax); ax=(ax[0]/l,ax[1]/l); p.hebel[f_]={}
        for lab in paar[f_]:
            q=[(x-wo[r][0],y-wo[r][1]) for a,x,y in t if a==lab and nah(x,y,list(wo))==r]; g=q[0][0]*ax[0]+q[0][1]*ax[1] if len(q)==1 else 0
            if abs(g)>1.5: p.hebel[f_][lab]=(ax[0]*math.copysign(1,g),ax[1]*math.copysign(1,g)); p.hebel[f_][lab]=(r,p.hebel[f_][lab])
        voll&=len(p.hebel[f_])==2 and len({v[1] for v in p.hebel[f_].values()})==2
    if not S(voll,'jede Hebelstellung hat eine eigene Aufschrift in Hebelrichtung'): return None
    def h(f_,lab): d=p.hebel[f_][lab][1]; return ('rechts' if d[0]>0 else 'links') if abs(d[0])>.7 else ('unten' if d[1]>0 else 'oben')
    G=lambda fi=100,**k:messbox(p,{**NORM,**k},fi)
    M=G()
    W=G(QUELLE='WET'); S(abs(M[0,0])>.5 and abs(M[0,1])<1e-6 and abs(W[0,1])>.5 and abs(W[0,0])<1e-6,f'Hebel {h("QUELLE","DRY")} = "DRY" gibt INPUT an OUTPUT, Hebel {h("QUELLE","WET")} = "WET" gibt RETURN an OUTPUT')
    a0,a34=dB(M[0,0]),dB(G(INPUT=MINUS+'34 dB')[0,0]); S(-1.5<a0<=0 and abs(a34+34)<1.5,f'INPUT: Hebel {h("INPUT","0 dB")} = "0 dB" misst {a0:.1f} dB, Hebel {h("INPUT",MINUS+"34 dB")} = "{MINUS}34 dB" misst {a34:.1f} dB')
    O=G(SEND='OFF'); S(abs(M[1,0])>.5 and abs(O[1,0])<1e-6,f'SEND: Hebel {h("SEND","ON")} = "ON" gibt INPUT aus, Hebel {h("SEND","OFF")} = "OFF" ist still')
    c0,c20=dB(W[0,1]),dB(G(QUELLE='WET',COARSE=MINUS+'20 dB')[0,1]); S(-3.6<c0<0 and abs(c20+20)<1.5,f'COARSE: Hebel {h("COARSE","0 dB")} = "0 dB" misst {c0:.1f} dB, Hebel {h("COARSE",MINUS+"20 dB")} = "{MINUS}20 dB" misst {c20:.1f} dB (FINE rechts)')
    zl=[(a,x-wo[poti][0],y-wo[poti][1]) for a,x,y in t if a in(MINUS+'37 dB',MINUS+'3 dB') and nah(x,y,list(wo))==poti]; ld={a:x for a,x,y in zl}; l0=dB(G(0,QUELLE='WET')[0,1]); S(ld.get(MINUS+'37 dB',0)<-2 and ld.get(MINUS+'3 dB',0)>2 and -40<l0<-36 and abs(c0+3)<1,f'FINE: links steht "{MINUS}37 dB", gemessen {l0:.1f} dB, rechts "{MINUS}3 dB", gemessen {c0:.1f} dB')
    pt=bed[poti]; zeiger=(pt['flach_links']+D['knopf']['strich_zu_flach'])%360; ende=(zeiger+pt['drehweg'])%360; striche=[]
    for e in _.iter('{http://www.w3.org/2000/svg}path'):
        q=re.fullmatch(r'M([\d.]+) ([\d.]+)L([\d.]+) ([\d.]+)',e.get('d'))
        if q:
            a=[float(x) for x in q.groups()]; x,y=(a[0]+a[2])/2-wo[poti][0],(a[1]+a[3])/2-wo[poti][1]
            if math.hypot(x,y)<9: striche.append(math.degrees(math.atan2(x,-y))%360)
    S(len(striche)==2 and min(abs(s_-zeiger) for s_ in striche)<4 and min(abs(s_-ende) for s_ in striche)<4,f'Knopfstrich zeigt an den Anschlaegen auf {zeiger:.0f} und {ende:.0f} Grad, die Striche der Front stehen bei '+' und '.join(f'{s_:.0f}' for s_ in sorted(striche,reverse=True)))
    return p

# ---------------------------------------------------------------- Stufe 5
def stellung(txt):
    s=dict(NORM); fi=None
    for w,f_ in((r'INPUT (−?\d+ dB)','INPUT'),(r'COARSE (−?\d+ dB)','COARSE'),(r'\b(DRY|WET)\b','QUELLE'),(r'SEND (?:auf )?(ON|OFF)','SEND')):
        m=re.search(w,txt)
        if m: s[f_]=m[1]
    m=re.search(r'FINE (?:ganz )?(rechts|links|Mitte)',txt)
    return s,{'rechts':100,'links':0,'Mitte':50,None:100}[m and m[1]]
def alle16():
    for i in('0 dB',MINUS+'34 dB'):
        for q in('DRY','WET'):
            for s in('ON','OFF'):
                for c in('0 dB',MINUS+'20 dB'): yield dict(INPUT=i,QUELLE=q,SEND=s,COARSE=c)
def messen(F,S,p,D):
    T=tabelle(F['3_Dokumentation/7_Nachbauen.md'].decode(),'Messung'); S(len(T)>=12,f'Messtabelle der README hat {len(T)} Zeilen'); N=p.N; alle=[Kreis(p,s,f) for s in alle16() for f in(0,100)]; X=lambda n,a:(n,'XLR',a); J=lambda n,a:(n,'KLINKE',a)
    for i,z in enumerate(T,1):
        m,st,so=z['Messung'],z['Stellung'],z['Soll'].split('. ')[0]; w=re.search(r'([\d.,]+) (kΩ|Ω)',so); soll=zahl(w[1])*(1e3 if w[2]=='kΩ' else 1) if w else None; tol=re.search(r'±([\d,]+) kΩ',so); K=alle if st=='beliebig' else [Kreis(p,*stellung(st))]; name=f'Zeile {i}: '+re.sub(r'\*\*|, vor dem.*|\(Absch.*','',m)[:70].strip()+(f' [{st}]' if st!='beliebig' else ''); q=re.match(r'(INPUT|RETURN|SEND|OUTPUT) Pin (\d) gegen Pin (\d)$',m)
        if q:
            v=K[0].ohm(X(q[1],q[2]),X(q[1],q[3])); t=zahl(tol[1])*1e3 if tol else .03*soll; S(abs(v-soll)<=t,f'{name}: {v/1e3:.1f} kΩ, Soll {soll/1e3:.1f} kΩ')
        elif m.startswith('Klinke SEND und OUTPUT'):
            q=re.search(r'Spitze, Ring, Schaft .* Pin (\d), (\d), (\d)',m); S(q and all(k.ohm(J(n,a),X(n,b))==0 for k in K[:2] for n in('SEND','OUTPUT') for a,b in zip('TRS',q.groups())),f'{name}: 0 Ω')
        elif m.startswith('Kapazität'):
            q=re.match(r'Kapazität (SEND|OUTPUT) Pin 2 gegen Pin 3, dabei an INPUT Pin 2 mit Pin 3 verbunden$',m); soll=zahl(re.search(r'etwa (\d+) µF',so)[1]); v=0; k=K[0]
            if q: k.B.join(X('INPUT','2'),X('INPUT','3')); k.V.append((X(q[1],'2'),X(q[1],'3'),1e3,0,1.)); u=k.ac(X(q[1],'1'),[(X(q[1],'2'),X(q[1],'3'))],[100])[0,0,0]; v=((1-u)/1e3/u).imag/(2*math.pi*100)*1e6
            S(q and abs(v/soll-1)<.1,f'{name}: {v:.1f} µF, Soll etwa {soll:.0f} µF')
        elif 'untereinander' in m:
            v=min(k.ohm(X(n,a),X(n,b)) for k in K for n in('SEND','OUTPUT') for a,b in('12','13','23')); S(v>1e6,f'{name}: in allen 32 Stellungen ueber 1 MΩ')
        elif 'jede Buchse gegen jede andere' in m:
            v=min(k.ohm(X(a,x),X(b,y)) for k in K for i_,a in enumerate(NAMEN) for b in list(NAMEN)[i_+1:] for x in '123' for y in '123' if x+y!='11'); S(v>zahl(w[1])*1e3,f'{name}: mindestens {v/1e3:.2f} kΩ, Grenze {w[1]} kΩ')
        elif m=='Pin 1 INPUT gegen Gehäuse und gegen Deckel, an einer blanken Stelle':
            v=[k.ohm(X('INPUT','1'),p.chassis[2]) for k in K]; S(max(v)==soll==0,f'{name}: {max(v):.0f} Ω über H1')
        elif re.match(r'Pin 1 (\w+) gegen (Pin 1 INPUT|Gehäuse)$',m):
            n=re.search(r'Pin 1 (\w+)',m)[1]; ziel=X('INPUT','1') if 'INPUT' in m.split('gegen')[1] else p.chassis[2]; v=[k.ohm(X(n,'1'),ziel) for k in K]; S(max(v)<soll*1.03 and min(v)>soll*.97,f'{name}: {v[0]:.0f} Ω, Soll {soll:.0f} Ω')
        else: S(False,f'{name}: Zeile nicht verstanden, Test erweitern')
    return p

# ---------------------------------------------------------------- Stufe 6
FS=48000
def signal(kurz):
    """kuenstliche Sprache, danach Akkord und Gleitton 20 Hz bis 20 kHz; Effektivwert der Sprache = 1"""
    r=np.random.default_rng(7); T=.4 if kurz else 1.4; t=np.arange(int(T*FS))/FS; f0=120*(1+.25*np.sin(2*np.pi*1.3*t))*(1+.02*np.sin(2*np.pi*5*t)); ph=2*np.pi*np.cumsum(f0)/FS; x=np.zeros_like(t)
    for k in range(1,60):
        fr=k*f0; a=sum(g/(1+((fr-c-60*np.sin(2*np.pi*2*t))/b)**2) for c,b,g in((600,90,1.),(1300,120,.5),(2600,200,.25),(3500,300,.12)))/k**.3; x+=a*np.sin(ph+k*k*.3)*(fr<9000)
    x*=np.clip(np.sin(2*np.pi*3.1*t),0,1)**.6; x+=.15*r.normal(size=len(t))*(np.sin(2*np.pi*3.1*t+3.6)>.8)
    if not kurz: tk=np.arange(int(.6*FS))/FS; x=np.concatenate([x,.6*x.std()*sum(np.sin(2*np.pi*f*tk*(1+0*tk)) for f in(82.4,164.8,247,329.6,415.3))*np.exp(-3*tk)*np.minimum(1,tk*200)])
    x/=math.sqrt((x**2).mean()); n1=len(x); L=.5 if kurz else 1.; ts=np.arange(int(L*FS))/FS; k=L/math.log(1000); sw=1.4*np.sin(2*np.pi*20*k*(np.exp(ts/k)-1))*np.minimum(1,ts*100)*np.minimum(1,(L-ts)*400)
    return np.concatenate([x,np.zeros(4800)]),n1,np.concatenate([sw,np.zeros(9600)])   # Gleitton laeuft getrennt, sonst stoert das Ausklingen der Elkos die Messung
def laufen(kr,u):
    """Zeitbereich fuer viele Netze zugleich, Trapezregel mit 96 kHz (Ein- und Ausgabe 48 kHz).
    kr: [(Kreis,Erde,Paare)], u: [Zeit,Kanal] -> je Netz [Zeit,Paar]. Knoten ohne Kapazitaet werden vorher eliminiert."""
    N=len(u); U=np.fft.rfft(u,axis=0); u=np.fft.irfft(np.concatenate([U,np.zeros((N-len(U)+1,u.shape[1]))]),2*N,axis=0)*2; h=.5/FS; M=[]
    for k,e,pp in kr:
        G,C,Q=k.bau(e); O=k.zeile(pp); Q=np.pad(Q,((0,0),(0,u.shape[1]-Q.shape[1]))); c=np.abs(C).sum(1)>0; a=~c; R=np.linalg.inv(G[np.ix_(a,a)]); Gc=G[np.ix_(c,c)]-G[np.ix_(c,a)]@R@G[np.ix_(a,c)]; Qc=Q[c]-G[np.ix_(c,a)]@R@Q[a]; Cc=C[np.ix_(c,c)]; L=np.linalg.inv(Cc/h+Gc/2)
        M.append((L@(Cc/h-Gc/2),L@Qc,O[:,c]-O[:,a]@R@G[np.ix_(a,c)],O[:,a]@R@Q[a]))
    n=max(len(m[0]) for m in M); A=np.zeros((len(M),n,n)); B=np.zeros((len(M),n,u.shape[1]))
    for i,m in enumerate(M): k=len(m[0]); A[i,:k,:k]=m[0]; B[i,:k]=m[1]
    um=np.concatenate([u[:1]/2,(u[1:]+u[:-1])/2]); x=np.zeros((len(M),n,1)); X=np.zeros((N,len(M),n)); an=np.einsum('bnk,tk->tbn',B,um)[...,None]
    for j in range(2*N):
        x=A@x+an[j]
        if j%2==0: X[j//2]=x[:,:,0]
    return [X[:,i,:len(m[0])]@m[2].T+u[::2]@m[3].T for i,m in enumerate(M)]
ERDE='erde'
def aufbau(p,s,stell,fine,verst=1.,tol=None):
    """Box mit Kabeln und Geraeten. Kanal 0 Quelle, Kanal 1 Brummspannung zwischen den Geraete-Erden"""
    k=Kreis(p,stell,fine,tol); N=p.N; kab=.1; q=s['quelle']; z=s['ziel']; fe=s.get('fxein'); fa=s.get('fxaus')
    def kabel(v,n,c): k.R.append((v,N[n,c],kab))
    # Quelle an INPUT
    def ausgang(a,g,sym):   # Innenwiderstand: symmetrisch je zur Haelfte in beiden Leitungen
        k.C.append((a+'0',a+'1',g.get('c',1e-3),'')); k.R+=[(a+'0',a+'1',1e8),(a+'1',a+'+',g['r']/2 if sym else g['r'])]
        if sym: k.R.append((a+'m',a+'-',g['r']/2))
        else: k.B.join(a+'m',a+'-')
    ausgang('q',q,q['sym']); k.V.append(('q0','qm',1.,0,1.))
    kabel('q+','INPUT','2'); kabel('q-','INPUT','3')
    if q['sym']: k.R+=[('q-','qg',1e4),('q+','qg',1e4),('qg',N['INPUT','1'],kab)]   # Schirm
    else: k.B.join('q-','qg'); k.R.append(('qg',N['INPUT','1'],kab))               # Mono-Stecker: Ring und Schaft zusammen
    k.R.append(('qg',ERDE,.1 if q.get('erde') else 1e7)); k.C.append((N['INPUT','2'],N['INPUT','3'],1e-9,''))
    def eingang(v2,v3,g,art):
        if art=='mic': k.R+=[(v2,v3,1/(1/3000-1/13600)),(v2,g,6800),(v3,g,6800*1.001)]
        elif art=='line': k.R+=[(v2,v3,1/(1/10e3-1/40e3)),(v2,g,20e3),(v3,g,20e3*1.001)]
    for c in '23': kabel('z'+c,'OUTPUT',c)
    k.R.append((ERDE,N['OUTPUT','1'],kab)); eingang('z2','z3',ERDE,z); k.C.append(('z2','z3',1e-9,'')); s_aus=('z2','z3')
    k.V.append(('fg',ERDE,.1,1,1.)); ein=(N['SEND','2'],N['SEND','3'])
    if fe in('mic','line'):
        for c in '23': kabel('f'+c,'SEND',c)
        k.R.append(('fg',N['SEND','1'],kab)); eingang('f2','f3','fg',fe); ein=('f2','f3')
    elif fe=='pedal': kabel('f2','SEND','2'); k.R+=[('fg',N['SEND','1'],kab),('f2','fg',1e6)]; ein=('f2','fg')   # Stereokabel mit offenem Ring
    if fa:
        ausgang('r',fa,fa['sym']); k.G.append(('r0','rm',1.,verst,*ein))
        kabel('r+','RETURN','2'); kabel('r-','RETURN','3'); k.C.append((N['RETURN','2'],N['RETURN','3'],1e-9,''))
        if fa['sym']: k.R+=[('r+','fg',1e4),('r-','fg',1e4),('fg',N['RETURN','1'],kab)]
        else: k.B.join('r-','fg'); k.R.append(('fg',N['RETURN','1'],kab))
    tv=[(a,b) for t,a,b,_ in k.D if t=='t']; return k,[s_aus,ein,(N['SEND','2'],N['SEND','3'])]+tv+[(N['INPUT','1'],N['SEND','1'])]
def spanne(t):
    """'1 bis 10 mV' oder 'ca. 1,2 V' -> (kleinster, groesster) Wert in Volt"""
    m=re.search(r'([\d,]+)(?: bis ([\d,]+))? (mV|V)',t)
    if not m: return None
    f=.001 if m[3]=='mV' else 1; a=zahl(m[1])*f; return a,zahl(m[2])*f if m[2] else a
def faelle(F,S):
    """Aufbauten und Schalterstellungen aus dem Text der Dokumentation"""
    ge=F['3_Dokumentation/3_Geraete.md'].decode(); T=tabelle(ge,'Typischer Pegel'); g=lambda m:m[1] if m else None
    zei=lambda n:next((z for z in T if n in z['Gerät']),{'INPUT':'?','Typischer Pegel':'','Geht?':'?'})
    ped=g(re.search(r'\*\*Pedale immer mit COARSE (−?\d+ dB)',ge)); lm=g(re.search(r'Line-Geräte mit (−?\d+ dB), wenn OUTPUT an einem Mikrofoneingang',ge)); ll=g(re.search(r'An einem Line-Eingang COARSE (−?\d+ dB) und FINE weit rechts',ge)); cl=g(re.search(r'Hängt OUTPUT an einem Line-Eingang, COARSE (−?\d+ dB) und FINE ganz rechts',ge)); cm=g(re.search(r'\*\*Cinch-Ausgänge und Röhrengeräte\*\* mit (−?\d+ dB), wenn OUTPUT an einem Mikrofon',ge)); li=g(re.search(r'Bei Line-Eingängen immer (−?\d+ dB) nehmen',ge)); mp=re.search(r'1\. INPUT auf (−?\d+ dB), SEND auf (ON|OFF), COARSE auf (−?\d+ dB)',ge); m0=g(re.search(r'\| (−?\d+ dB) \|[^\n]*Geräte mit Mikrofonpegel',F['3_Dokumentation/8_Pegel.md'].decode())); dn=g(re.search(r'direkt an SEND\*\* geht nur mit Line-Pegel und INPUT (−?\d+ dB)',ge)); dl=re.search(r'DRY ist dann je nach Quelle etwa (\d+) bis (\d+) dB lauter',ge); dl=dl and tuple(map(float,dl.groups()))
    if not S(all((ped,lm,ll,cl,cm,li,mp,m0,dn,dl)),'alle Regeln fuer INPUT und COARSE im Text der Dokumentation gefunden'): return []
    mic=dict(r=150,sym=True); pro=dict(r=100,sym=True,erde=True); key=dict(r=600,sym=False,c=22e-6); cin=dict(r=1000,sym=False,c=10e-6); pc=dict(r=100,sym=False,c=100e-6); bas=dict(r=1000,sym=False,c=10e-6)
    ifc=dict(r=100,sym=True,u=.3); pdl=dict(r=1000,sym=False,c=1e-6,u=.2); roe=dict(r=1000,sym=False,c=2.2e-6,u=.3); L=[]
    def f(name,ger,q,ziel,ein,aus,inp,coa,**k):
        z=zei(ger); sp=spanne(z['Typischer Pegel']); L.append(dict(name=name,quelle=dict(q,u=k.pop('u',None) or math.sqrt(sp[0]*sp[1]) if sp or 'u' in k else .01),ziel=ziel,fxein=ein,fxaus=aus,INPUT=inp or z['INPUT'],COARSE=coa,**k))
    f('Mikrofon, Interface am Line-Ausgang','Dynamisches Mikrofon',mic,'mic','mic',ifc,None,lm,datei='mikrofon')
    f('Mikrofon, Interface und Pedal, Weg A','Dynamisches Mikrofon',mic,'mic','mic',pdl,mp[1],mp[3])
    f('Mikrofon, Pedal am Interface, Weg B','Dynamisches Mikrofon',mic,'mic','mic',dict(ifc,u=.2),mp[1],mp[3])
    f('Mikrofon, Bearbeitung mit Mikrofonpegel','Dynamisches Mikrofon',mic,'mic','mic',dict(r=150,sym=True,u=.006),None,m0)
    f('Funkmikrofon mit Mikrofonpegel','Funkmikrofon',dict(r=150,sym=True,erde=True),'mic','mic',ifc,'0 dB',lm)
    f('Profi-Line an Mikrofoneingaenge','Profi-Line',pro,'mic','mic',dict(ifc,u=1.2),None,lm)
    f('Profi-Line an Line-Eingaenge','Profi-Line',pro,'line','line',dict(ifc,u=1.2),li,ll,rechts=True)
    f('Keyboard an Mikrofoneingaenge','Keyboard',key,'mic','mic',ifc,None,lm)
    f('HiFi mit Cinch an Mikrofoneingaenge','HiFi',cin,'mic','mic',ifc,None,lm)
    f('PC ueber Mono-Mischadapter','PC, Handy',pc,'mic','mic',ifc,None,lm)
    f('Aktiver Bass an Mikrofoneingaenge','Aktiver Bass',bas,'mic','mic',ifc,None,lm)
    f('Passive Gitarre ueber DI-Box','Passive E-Gitarre',mic,'mic','mic',ifc,None,lm,u=.01)
    f('Line-Ausgang fuer Aktivbox','Line-Ausgang, der sonst',pro,'mic','mic',ifc,None,lm)
    f('Mikrofon, Roehrengeraet an RETURN','Dynamisches Mikrofon',mic,'mic','mic',roe,None,cm)
    f('Keyboard an Line, Roehrengeraet an RETURN','Keyboard',key,'line','line',roe,li,cl,rechts=True)
    f('Profi-Line an Line, Pedal (Verstaerkung 1) direkt an SEND','Profi-Line',pro,'line','pedal',dict(pdl,u=None),dn,ped,rechts=True,lauter=dl)
    f('Keyboard an Line, Pedal (Verstaerkung 1) direkt an SEND','Keyboard',key,'line','pedal',dict(pdl,u=None),dn,ped,rechts=True,lauter=dl)
    f('Mikrofon, SEND nur fuer Aufnahme','Dynamisches Mikrofon',mic,'mic','mic',None,None,lm)
    return L
def newton(k,erde,u,h,vc,messen,schritte):
    """Zeitbereich mit Dioden (rueckwaerts Euler). u(t)->Kanalwerte, schritte: Zeitschritte. vc: Elko-Spannungen, wird fortgeschrieben"""
    G,C0,Q=k.bau(erde); n=len(G); I=k.I; O=k.zeile(messen); D_=[(t,I(a),I(b)) for t,a,b,_ in k.D]; caps=[(I(a),I(b),c,i,nm) for i,(a,b,c,nm) in enumerate(k.C)]; x=np.zeros(n); aus=[]; t=0
    sp=lambda x,a,b:(x[a] if a>=0 else 0.)-(x[b] if b>=0 else 0.); v=[vc.get(c[4],0.) if c[4] else 0. for c in caps]; hx=None
    for h in schritte:
        t+=h
        if h!=hx: Gh=G+C0/h; hx=h
        rh=Q @ np.atleast_1d(u(t))
        for (a,b,c,_,_),vv in zip(caps,v):
            if a>=0: rh[a]+=c/h*vv
            if b>=0: rh[b]-=c/h*vv
        for it in range(200):
            M=Gh.copy(); r=rh.copy()
            for art,a,b in D_:
                w=sp(x,a,b)
                if art=='d': e=math.exp(min(w/.047,45)); i0,g=2e-9*(e-1),2e-9*e/.047+1e-12; 
                else:
                    s_=1 if w>=0 else -1; z=min((abs(w)-16.7)/.35,60)
                    if z>0: i0=s_*(1e-3+(abs(w)-16.7)/.9); g=1/.9
                    else: e=1e-3*math.exp(z); i0,g=s_*e+w*6e-8,e/.35+6e-8
                    if abs(w)<.3: i0=w*6e-8; g=6e-8
                j=i0-g*w
                for q,vz in((a,1),(b,-1)):
                    if q>=0: r[q]-=vz*j; M[q,q]+=g
                if a>=0 and b>=0: M[a,b]-=g; M[b,a]-=g
            y=np.linalg.solve(M,r); d=y-x; m=np.abs(d).max(); x=x+d*min(1,(1 if it<40 else .3)*(1. if m<2 else 2/m if m<60 else 4/m)) if m>1e-9 else y
            if m<1e-7: break
        v=[sp(x,a,b) for a,b,*_ in caps]; aus.append((t,O@x))
    for c,vv in zip(caps,v):
        if c[4]: vc[c[4]]=vv
    return np.array([a[0] for a in aus]),np.array([a[1] for a in aus])
def unfall(p,wo,S):
    """48 V an SEND oder OUTPUT: laden, Kurzschluss, entladen nach Anleitung, weiter benutzen"""
    N=p.N; st=dict(NORM); el=[r for r,t in p.teile.items() if t['art']=='ELKO']; vc={}
    def box(ger=True,kabel=True,kurz=False,neu=False):
        k=Kreis(p,st,100); e=N[wo,'1']
        if ger:   # Geraete mit 100 Ω je Leitung an INPUT, Mikrofoneingang am anderen Ausgang
            k.R+=[(N['INPUT',c],N['INPUT','1'],100) for c in '23']; an='OUTPUT' if wo=='SEND' else 'SEND'; k.R+=[(N[an,c],N[an,'1'],1500) for c in '23']
        k.V.append(('48','e48',1.,0,1.)); k.B.join('e48',e)
        if kabel: k.R+=[(N[wo,c],'48',6800) for c in '23']
        if kurz: k.R+=[(N[n,c],N[n,'1'],.05) for n in((wo,) if ger else('SEND','OUTPUT')) for c in '23']
        if neu: k.R+=[(N[wo,c],N[wo,'1'],1500) for c in '23']
        return k,e
    ms=[(N['INPUT','2'],N['INPUT','1']),(N['INPUT','3'],N['INPUT','1']),(N[wo,'2'],N[wo,'1']),(N[wo,'3'],N[wo,'1'])]; lang=[.002]*1000; spitz=[1e-6]*300+[1e-5]*200+[1e-3]*300; an=lambda t:np.array([48.]); aus=lambda t:np.array([0.])
    k,e=box(); newton(k,e,an,0,vc,ms,lang); zwei=[r for r in el if abs(vc[r])>40]; S(len(zwei)==2 and all(vc[r]*(1 if p.teile[r]['plus']=='1' else -1)>0 for r in zwei) and all(abs(vc[r])<p.teile[r]['spannung'] for r in el),f'48 V an {wo}: nur {" und ".join(sorted(zwei))} laden sich, richtig gepolt, {max(abs(v) for v in vc.values()):.0f} V von erlaubten 63 V')
    v0=dict(vc); k,e=box(kurz=True); t,y=newton(k,e,an,0,vc,ms,spitz); s=y[:,:2].min(); MESS['sp'].append(-s); S(-21.5<=s<=-15,f'48 V an {wo}, dann Kurzschluss: Spitze am Geraet an INPUT {s:.0f} V statt −48 V (Dokument: bis −21 V)')
    vc=dict(v0); k,e=box(ger=False,neu=True); t,y=newton(k,e,aus,0,dict(v0),ms,spitz[:50]); ohne=np.abs(y[:,2:]).max(); MESS['st'].append(ohne)
    k,e=box(); newton(k,e,aus,0,vc,ms,lang); k,e=box(ger=False,kabel=False,kurz=True); newton(k,e,aus,0,vc,ms,spitz[:500]+[.002]*1000)
    rest=max(abs(v) for v in vc.values()); k,e=box(neu=True,kabel=False); t,y=newton(k,e,aus,0,dict(vc),ms,spitz[:50]); mit=np.abs(y).max(); S(rest<.5 and mit<.5 and ohne>5,f'nach dem Entladen laut Anleitung bekommt das naechste Geraet an {wo} hoechstens {mit*1000:.0f} mV, ohne Entladen {ohne:.0f} V')
    # weiter benutzen: 1 kHz wie vorher
    def ton(vc):
        k=Kreis(p,st,100); k.V.append((N['INPUT','2'],N['INPUT','3'],150,0,1.)); k.R+=[(N[n,'2'],N[n,'3'],3000) for n in('OUTPUT','SEND')]; h=1/48000; t,y=newton(k,N['INPUT','1'],lambda t:np.array([.01*math.sin(2*np.pi*1000*t)]),0,dict(vc),[(N['OUTPUT','2'],N['OUTPUT','3'])],[h]*480); return y[-240:,0].std()
    d=dB(ton(vc)/ton({})); S(abs(d)<.1,f'danach klingt die Box wie vorher ({d:+.2f} dB)')
def wav(pfad,x):
    with wave.open(pfad,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
def benutzen(F,S,p,D,kurz=False,ordner=None):
    x,n1,xs=signal(kurz); L=faelle(F,S)
    if not L: return None
    X=np.abs(np.fft.rfft(x[:n1]))**2; fr=np.fft.rfftfreq(n1,1/FS); kan=np.geomspace(30,16000,28); gew=np.array([X[(fr>=a)&(fr<b)].sum() for a,b in zip(kan,kan[1:])]); fm=np.sqrt(kan[1:]*kan[:-1])
    tol={r:v for r,v in zip(sorted(r for r,t in p.teile.items() if t['art']=='ELKO'),(.02,-.02,.02,-.02))}   # Paare 4 % auseinander, laut README erlaubt
    tol.update({r:(.01 if i%2 else -.01)*(.1 if t['wert']==1e4 else 1) for i,(r,t) in enumerate((r,t) for r,t in sorted(p.teile.items()) if t['art']=='R')})
    lauf=[]
    def pegel(s,q,fi,v,i=0):
        k,pp=aufbau(p,s,dict(INPUT=s['INPUT'],COARSE=s['COARSE'],SEND='ON',QUELLE=q),fi,v,tol); h=k.ac(ERDE,pp[:2],fm)[:,i,0]; return math.sqrt((np.abs(h)**2*gew).sum()/gew.sum())
    for s in L:
        if s['INPUT'] not in p.hebel['INPUT'] or s['COARSE'] not in p.hebel['COARSE']: S(False,f'{s["name"]}: Stellung INPUT "{s["INPUT"]}", COARSE "{s["COARSE"]}" gibt es nicht'); continue
        a=s['fxaus']; s['v']=0 if not a else 1. if a['u'] is None else a['u']/(pegel(s,'DRY',100,0,1)*s['quelle']['u']); s['dry']=pegel(s,'DRY',100,s['v']); s['fine']=100
        if a:   # wie beschrieben: ganz links beginnen, nach rechts drehen, bis WET so laut ist wie DRY (Schritte von 1 Grad)
            lo,hi=0,300
            if pegel(s,'WET',100,s['v'])>s['dry']:
                while hi-lo>1:
                    m=(lo+hi)//2
                    if pegel(s,'WET',m/3,s['v'])>=s['dry']: hi=m
                    else: lo=m
                s['fine']=min((lo,hi),key=lambda g:abs(dB(pegel(s,'WET',g/3,s['v'])/s['dry'])))/3
        for q,snd in(('DRY','ON'),('WET','ON'),('WET','OFF')): 
            if a or q=='DRY': lauf.append((s,q,snd,aufbau(p,s,dict(INPUT=s['INPUT'],COARSE=s['COARSE'],SEND=snd,QUELLE=q),s['fine'],s['v'],tol)))
    n=len(x); u=np.zeros((n,2)); u[:,0]=x; netze=[(k,ERDE,pp) for *_,(k,pp) in lauf]; Y=laufen(netze,u); us=np.zeros((len(xs),2)); us[:,0]=xs; Ys=laufen(netze,us); tb=np.arange(FS//5+FS//5)/FS; b=np.zeros((len(tb),2)); b[:,1]=1e-3*math.sqrt(2)*(.95*np.sin(2*np.pi*50*tb)+.31*np.sin(2*np.pi*150*tb)); Yb=laufen(netze,b); E=defaultdict(dict)
    for (s,q,snd,_),y,yb,ys in zip(lauf,Y,Yb,Ys): E[s['name']][q+snd]=(s,y*s['quelle']['u'],yb[FS//5:],ys)
    ref=np.fft.rfft(xs); fq=np.fft.rfftfreq(len(xs),1/FS); eff=lambda a:math.sqrt((a**2).mean())
    for name,e in E.items():
        s,yd,bd,gd_=e['DRYON']; d=yd[:n1,0]; q=u[:n1,0]*s['quelle']['u']; grenze={'mic':3.5,'line':17.}[s['ziel']]; info=f'INPUT {s["INPUT"]}, COARSE {s["COARSE"]}'
        def gang(y,lo=40,hi=16000):
            H=np.abs(np.fft.rfft(y[:,0])/ref); g=np.array([H[(fq>f_/1.1)&(fq<f_*1.1)].mean() for f_ in np.geomspace(lo,hi,24)]); r_=H[(fq>900)&(fq<1100)].mean(); return max(abs(dB(v/r_)) for v in g)
        teile=[]
        def plus(ok,t): teile.append((bool(ok),t))
        soll=0 if s['INPUT']=='0 dB' else -34; dq=dB(eff(d)/eff(q)); plus(abs(dq-soll)<=2.6,f'DRY {dq:.1f} dB'); plus(np.corrcoef(d,q)[0,1]>.98,'Polung DRY gleich'); g=gang(gd_); plus(g<1,f'Frequenzgang DRY ±{g:.1f} dB'); br=dB(eff(d)/max(eff(bd[:,0]),1e-15)); MESS['br'].append(br); MESS['g'].append(g); plus(br>45,f'Brummen DRY {br:.0f} dB darunter')
        snr=eff(yd[:n1,1]); plus(abs(dB(snr/eff(q))-soll)<=(8 if s['fxein']=='pedal' else 2.6),'SEND gibt das Original aus')
        if s['fxaus']:
            _,yw,bw,gw=e['WETON']; w=yw[:n1,0]; dw=dB(eff(w)/eff(d))
            if 'lauter' in s: plus(s['lauter'][0]-1<-dw<s['lauter'][1]+1,f'DRY {-dw:.0f} dB lauter als WET, Dokument sagt etwa {s["lauter"][0]:.0f} bis {s["lauter"][1]:.0f}')
            elif s.get('rechts'): MESS['re'].append(-dw); plus(-3<=dw<=1,f'WET {dw:+.1f} dB (FINE rechts)')
            else: plus(abs(dw)<=1,f'WET {dw:+.1f} dB bei FINE {s["fine"]:.0f} %')
            plus(np.corrcoef(w,q)[0,1]>.95,'Polung WET gleich'); g=gang(gw); plus(g<1.5,f'Frequenzgang WET ±{g:.1f} dB'); br=dB(eff(w)/max(eff(bw[:,0]),1e-15)); MESS['br'].append(br); MESS['g'].append(g); plus(br>40,f'Brummen WET {br:.0f} dB darunter'); yo=e['WETOFF'][1]; st=dB(max(np.abs(yo[:,0]).max(),1e-15)/np.abs(d).max()); plus(st<-70,f'SEND OFF: WET still')
        alle_=[v for w in e.values() for v in(w[1],w[3]*s['quelle']['u'])]; sp=max(np.abs(y[:,0]).max() for y in alle_); tv=max(np.abs(y[:,3:-1]).max(initial=0) for y in alle_); gd=max(np.abs(y[:,-1]).max() for y in alle_)+.002; plus(sp<grenze and tv<15 and gd<.3,f'nichts uebersteuert (Spitze {sp:.3g} V)')
        bad=[t for ok,t in teile if not ok]; S(not bad,f'{name} ({info}): '+(', '.join(t for _,t in teile) if not bad else 'NICHT GUT: '+', '.join(bad)))
        if ordner and s.get('datei'):
            pause=np.zeros((2400,1)); lang=lambda v:np.concatenate([v[1][:,:1],pause,v[3][:,:1]*s['quelle']['u']])[:,0]+np.resize(v[2][:,0],len(x)+2400+len(xs)); g=.12/eff(d)
            wav(f'{ordner}/{s["datei"]}_quelle.wav',.12*np.concatenate([x,pause[:,0],xs])); wav(f'{ordner}/{s["datei"]}_dry.wav',g*lang(e['DRYON'])); wav(f'{ordner}/{s["datei"]}_wet.wav',g*lang(e['WETON']))
    # alle 16 Stellungen: 1 kHz an INPUT, 1,7 kHz an RETURN
    t=np.arange(FS//5)/FS; u=np.stack([np.sin(2*np.pi*1000*t),np.sin(2*np.pi*1700*t)],1); kr=[]; ST=list(alle16())
    for st in ST:
        k=Kreis(p,st,100,tol); N=p.N; [k.V.append((N[a,'2'],N[a,'3'],150,i,1.)) for i,a in enumerate(('INPUT','RETURN'))]; [k.R.append((N[a,'2'],N[a,'3'],3000)) for a in('SEND','OUTPUT')]; kr.append((k,N['INPUT','1'],[(N['OUTPUT','2'],N['OUTPUT','3']),(N['SEND','2'],N['SEND','3'])]))
    Y=laufen(kr,u); m=slice(FS//10,FS//5); T2=t[m]; ton=lambda y,f_:2*abs((y[m]*np.exp(-2j*np.pi*f_*T2)).mean())
    for st,y in zip(ST,Y):
        a,b_,c,d=[dB(ton(y[:,i],f_)) for i in(0,1) for f_ in(1000,1700)]; ein=0 if st['INPUT']=='0 dB' else -34; ret=-3 if st['COARSE']=='0 dB' else -20.5; o=(a,b_,ein) if st['QUELLE']=='DRY' else (b_,a,ret)
        S(abs(o[0]-o[2])<=1.7 and o[1]<-80 and (abs(c-ein)<=1.7 if st['SEND']=='ON' else c<-80) and d<-80,'Stellung '+' / '.join(f'{k} {v}' for k,v in st.items() if k!='QUELLE')+f' / {st["QUELLE"]}: OUTPUT {"INPUT" if st["QUELLE"]=="DRY" else "RETURN"} {o[0]:.1f} dB, SEND '+(f'INPUT {c:.1f} dB' if st['SEND']=='ON' else 'still')+', sonst nichts')
    # Verzerrung bei hoechstem erlaubtem Line-Pegel +24 dBu, mit Dioden gerechnet
    k=Kreis(p,NORM,100); N=p.N; k.V+=[(N['INPUT',c],N['INPUT','1'],50,0,v) for c,v in(('2',.5),('3',-.5))]; k.R+=[(N[a,c],N[a,'1'],5000) for a in('SEND','OUTPUT') for c in '23']; h=1/96000; tt,y=newton(k,N['INPUT','1'],lambda t:np.array([17.35*math.sin(2*np.pi*1000*t)]),0,{},[(N['OUTPUT','2'],N['OUTPUT','3'])],[h]*(480 if kurz else 960)); z=np.abs(np.fft.rfft(y[-192:,0]-y[-192:,0].mean())); kl=math.sqrt((z[4:40:2]**2).sum())/z[2]; S(kl<1e-3,f'Klirrfaktor bei +24 dBu symmetrisch: {kl*100:.4f} %')
    for wo in('SEND','OUTPUT'): unfall(p,wo,S)
    return p

# ---------------------------------------------------------------- Stufe 7
STUFEN=[('FERTIGEN: Gerber und Bohrdateien',lambda F,S,p,D,k,o:fertigen(F,S)),('BESTUECKEN: BOM und CPL',lambda F,S,p,D,k,o:bestuecken(F,S,p,D)),('VERBINDEN: Folienkabel und Buchsen',lambda F,S,p,D,k,o:verbinden(F,S,p,D)),('GEHAEUSE: STL und Beschriftung',lambda F,S,p,D,k,o:gehaeuse(F,S,p,D)),('MESSEN: Multimeter-Tabelle der README',lambda F,S,p,D,k,o:messen(F,S,p,D)),('BENUTZEN: Ton, Brummen, Stoerfall',lambda F,S,p,D,k,o:benutzen(F,S,p,D,k,o))]
class Dateien(dict):
    """liest nur ausgelieferte Dateien und merkt sich, welche"""
    def __missing__(s,k):
        assert k.startswith('2_Quelldateien/Gehaeuse/beschriftung/') or k in('2_Quelldateien/Gehaeuse/gehaeuse.stl','2_Quelldateien/Gehaeuse/deckel.stl') or not k.startswith(('2_','5_')),'Quelldateien sind hier verboten'
        with open(os.path.join(REPO,k),'rb') as f: s[k]=f.read()
        return s[k]
def kette(F,D,laut=True,kurz=False,ordner=None):
    """ganze Kette; bricht nach der ersten Stufe mit Fehlern ab, wenn sie nur eine Gegenprobe ist"""
    p=None; n=0; anz=0
    for i,(name,f) in enumerate(STUFEN,1):
        S=Stufe(i,name,laut)
        try: p=f(F,S,p,D,kurz,ordner)
        except Exception as x: S(False,f'Stufe bricht ab: {type(x).__name__}: {x}'); p=None
        n+=len(S.fehler); anz+=S.n
        if S.fehler and not laut: return i,S.fehler
        if p is None and i<len(STUFEN): laut and print(f'        Stufen {i+1} bis {len(STUFEN)} nicht moeglich, weil Stufe {i} kein Ergebnis liefert'); return i,n,anz
    return (None,[]) if not laut else (None,n,anz)
def sabotagen():
    A,B=(f'1_Bestellung/JLCPCB/{n}/' for n in PLATINEN); BO=A+'stueckliste_bom_v23.csv'; GE='3_Dokumentation/3_Geraete.md'; ST='2_Quelldateien/Gehaeuse/gehaeuse.stl'; VO='2_Quelldateien/Gehaeuse/beschriftung/vorne.svg'
    def ers(k,a,b,n=1):
        def f(F,D): t=F[k].decode(); assert t.count(a)>=1,f'Sabotage greift nicht: {a}'; F[k]=t.replace(a,b,n).encode()
        return f
    def zipp(ord_,end,g):
        def f(F,D):
            Z=ord_+'gerber_v23.zip'; q=zipfile.ZipFile(io.BytesIO(F[Z])); o=io.BytesIO()
            with zipfile.ZipFile(o,'w') as w:
                for n in q.namelist(): t=q.read(n); w.writestr(n,g(t.decode()).encode() if n.endswith(end) else t)
            assert o.getvalue()!=F[Z]; F[Z]=o.getvalue()
        return f
    def schnitt_(t):   # laengste Leiterbahn weglassen
        q=max(re.finditer(r'X(-?\d+)Y(-?\d+)D02\*\nX(-?\d+)Y(-?\d+)D01\*\n(?=X-?\d+Y-?\d+D02|%|D)',t),key=lambda m:math.dist((int(m[1]),int(m[2])),(int(m[3]),int(m[4])))); return t[:q.start()]+t[q.end():]
    def bruecke(t):   # Loetbruecke zwischen zwei Kontakten eines Kabelsteckers
        q=[d for a,d,_,_ in gerber(t)[0] if a=='blitz' and d[0]==('R',[.3,1.3])]; netz=[n for a,d,n,_ in gerber(t)[0] if a=='blitz' and d[0]==('R',[.3,1.3])]
        i,j=next((i,j) for i in range(len(q)) for j in range(len(q)) if netz[i] and netz[j] and netz[i]!=netz[j] and math.dist(q[i][1:],q[j][1:])<.51); X=lambda d:f'X{round(d[1]*1e6)}Y{round(-d[2]*1e6)}'; nr=re.search(r'%ADD(\d+)R,0.300000X1.300000',t)[1]
        return t.replace('M02*',f'G01*\nD{nr}*\n{X(q[i])}D02*\n{X(q[j])}D01*\nM02*')
    def via(t): return t.replace('X120.0Y-81.5\n','')   # Leitung INR2
    def druck(tausche):   # Woerter im Aufdruck vertauschen: tausche(x,y) -> neuer Ort
        def g(t): a,b=t.split('%LPC*%',1) if '%LPC*%' in t else (t,None); a=re.sub(r'X(-?\d+)Y(-?\d+)D',lambda m:'X{}Y{}D'.format(*(round(v*1e6) for v in tausche(int(m[1])/1e6,int(m[2])/1e6))),a); return a if b is None else a+'%LPC*%'+b
        return g
    def namen(x,y):   # SEND und OUTPUT bei den XLR-Buchsen
        if not -123.2<y<-121.8: return x,y
        return (x+25.8 if 127<x<137 else x-25.8 if 153<x<163 else x),y
    def linksrechts(x,y):   # LEFT und RIGHT
        if not -82.3<y<-80.8: return x,y
        return (x+74 if 101<x<115 else x-74 if 175<x<189 else x),y
    def dreh(ord_,r,w):
        def f(F,D): CP=ord_+'bestueckung_cpl_v23.csv'; t=F[CP].decode(); n=re.sub(rf'(?m)^({r},.*,)(\d+)(\s*)$',lambda m:m[1]+str((int(m[2])+w)%360)+m[3],t); assert n!=t; F[CP]=n.encode()
        return f
    def spiegel(F,D):
        b=bytearray(F[ST]); n=int.from_bytes(b[80:84],'little'); a=np.frombuffer(b[84:],np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),n).copy(); a['v'][:,:,0]=a['v'][:,:,0].max()-a['v'][:,:,0]; a['v']=a['v'][:,::-1]; a['n'][:,0]*=-1; F[ST]=bytes(b[:84])+a.tobytes()
    def tausch(k,a,b):
        def f(F,D): t=F[k].decode(); assert a in t and b in t; F[k]=t.replace(a,'\0').replace(b,a).replace('\0',b).encode()
        return f
    def werte(F,D): tausch(BO,'"R7,R8"','"R18,R19"')(F,D)
    def ohne(F,D):
        CP=A+'bestueckung_cpl_v23.csv'; F[BO]='\n'.join(z for z in F[BO].decode().splitlines() if 'SMF15CA' not in z).encode(); F[CP]='\n'.join(z for z in F[CP].decode().splitlines() if not re.match(r'D[5-8],',z)).encode()
    def linear(F,D): D['teile']['C18213420']['kurve']=[[0,0],[5,0],[95,100],[100,100]]
    def kab(F,D): D['kabel']['kontakte']='verschiedene Seiten'; ers('1_Bestellung/README.md','Kontakte an beiden Enden auf derselben Seite','Kontakte an beiden Enden auf verschiedenen Seite')(F,D)   # passend beschrieben, passt aber nicht zu den Steckern
    return [(1,'eine Leiterbahn im Gerber fehlt',zipp(A,'F_Cu.gtl',schnitt_)),(1,'Loetbruecke am Kabelstecker',zipp(B,'F_Cu.gtl',bruecke)),(1,'ein Durchkontaktierungs-Loch fehlt',zipp(A,'-PTH.drl',via)),
     (2,'Elko C2 um 180 Grad gedreht',dreh(A,'C2',180)),(2,'Diode D3 um 180 Grad gedreht',dreh(B,'D3',180)),(2,'Schalter SW4 um 90 Grad gedreht',dreh(A,'SW4',90)),(2,'XLR-Buchse J6 um 180 Grad gedreht',dreh(B,'J6',180)),(2,'falsche LCSC-Nummer bei R7 und R8 (100 statt 4700 Ω)',ers(BO,'C17936','C17901')),
     (3,'Aufdruck SEND und OUTPUT vertauscht',zipp(B,'F_Silkscreen.gto',druck(namen))),(3,'Aufdruck LEFT und RIGHT vertauscht',zipp(B,'F_Silkscreen.gto',druck(linksrechts))),(3,'Folienkabel mit Kontakten auf verschiedenen Seiten (Type 2)',kab),
     (4,'Gehaeuse gespiegelt',spiegel),(4,'Aufschrift DRY und WET vertauscht',tausch(VO,'>DRY<','>WET<')),(4,'Aufschrift ON und OFF vertauscht',tausch(VO,'>ON<','>OFF<')),(4,'R7/R8 und R18/R19 in BOM samt Nummer vertauscht',werte),
     (5,'README: 12,0 statt 9,6 kΩ',ers('3_Dokumentation/7_Nachbauen.md','9,6 kΩ','12,0 kΩ')),(5,'lineares statt logarithmisches Poti geliefert',linear),
     (6,'Dokument: Mikrofon mit INPUT −34 dB',ers(GE,'| 1 bis 10 mV | 0 dB |','| 1 bis 10 mV | −34 dB |')),(6,'Dokument: Pedal mit COARSE 0 dB',ers(GE,'SEND auf ON, COARSE auf −20 dB','SEND auf ON, COARSE auf 0 dB')),(6,'Dokument: Line-Eingang mit COARSE −20 dB',ers(GE,'An einem Line-Eingang COARSE 0 dB','An einem Line-Eingang COARSE −20 dB')),(6,'Schutzdioden D5 bis D8 fehlen in BOM und CPL',ohne)]
MESS={'br':[],'g':[],'re':[],'sp':[],'st':[]}
def main():
    t0=time.time(); D=json.load(open(HIER+'/ende_zu_ende_daten.json',encoding='utf-8')); F=Dateien(); ordner=OPT.get('--wav')
    if ordner: os.makedirs(ordner,exist_ok=True)
    halt,n,anz=kette(F,D,ordner=ordner)
    try: b=open(HIER+'/../Ergebnisse/ergebnis_ende_zu_ende.md',encoding='utf-8').read(); q=[re.search(r'mindestens (\d+) dB unter dem Ton',b)[1],re.search(r'der Pegel höchstens ([\d,]+) dB ab',b)[1].replace(',','.'),re.search(r'(\d+) Prüfungen, 0 Fehler',b)[1],re.search(r'bis zu ([\d,]+) dB leiser',b)[1].replace(',','.'),re.search(r'kurz bis zu −(\d+) V',b)[1],re.search(r'Stoß von etwa (\d+) V',b)[1]]; ist=[f'{min(MESS["br"]):.0f}',f'{max(MESS["g"]):.1f}',str(anz),f'{max(MESS["re"]):.1f}',f'{max(MESS["sp"]):.0f}',f'{max(MESS["st"]):.0f}']
    except Exception as x: q,ist=['?'],[repr(x)]
    n+=q!=ist; print(('ok      ' if q==ist else 'FEHLER  ')+f'  Bericht ergebnis_ende_zu_ende.md nennt dieselben Zahlen: Bericht {q}, gerechnet {ist}'); print(f'\nKette: {anz} Pruefungen, {n} FEHLER, benutzte Dateien: '+', '.join(sorted(F)))
    if '--ohne-sabotage' not in OPT:
        print('\n--- Stufe 7: GEGENPROBE, jede Zeile ein absichtlich eingebauter Fehler ---')
        for st,name,f in sabotagen():
            G=Dateien(F); E=copy.deepcopy(D)
            try: f(G,E); i,fe=kette(G,E,laut=False,kurz=True); ok=i==st; t=f'faellt in Stufe {i} auf: {fe[0][:150]}' if i else 'faellt NICHT auf'
            except AssertionError as x: ok,t=False,f'Gegenprobe nicht moeglich ({x})'
            n+=not ok; print(('ok      ' if ok else 'FEHLER  ')+f'7 {name}: '+t+('' if ok else f' (erwartet: Stufe {st})'))
    print(f'Dauer {time.time()-t0:.0f} s'); print(f'ERGEBNIS: {n} FEHLER'); sys.exit(bool(n))
if __name__=='__main__': main()
