"""Laesst sich die Box zusammenbauen? Schiebt alle Teile am 3D-Modell hinein.   (braucht cadquery)
python einbau_testen.py platine.json modellordner [--druck=-0.3]   (Modelle aus modelle_laden.sh; --druck: Loecher und Spalte so viel enger)"""
import cadquery as cq,numpy as np,math,heapq,sys,os,time
H=os.path.dirname(os.path.abspath(__file__)); PJ,MO=sys.argv[1:3]; q=open(H+'/../../4_Quelldateien/Gehaeuse/gehaeuse_modell.py').read()
def bau(*opt):          # Teile und Gehaeuse ohne die Pruefungen
    import tempfile; alt=sys.argv; sys.argv=['x',PJ,tempfile.mkdtemp(),*opt,*alt[3:]]; g={'__name__':'m'}; exec(q[:q.index('# ---------------------------------------------------------------- PRUEFUNG')],g); sys.argv=alt; return g
fehler=0
def melde(ok,t): global fehler; fehler+=not ok; print('ok    ' if ok else 'FEHLER',t,flush=True)
# 1. gerade eingeschobene Teile
g=bau(); P=g['parts']; drin={'Gehaeuse'}; bb=lambda s:s.val().BoundingBox()
def schieb(t,namen,weg):
    bad=set()
    for d in weg:
        for a in namen:
            s=P[a].translate(d); u=bb(s)
            for b in drin:
                v=bb(P[b])
                if all(getattr(u,k+'min')<getattr(v,k+'max')-.01 and getattr(v,k+'min')<getattr(u,k+'max')-.01 for k in 'xyz') and sum(o.Volume() for o in s.intersect(P[b]).vals())>.05: bad.add((a,b,d))
    melde(not bad,t+(' %s'%sorted(bad)[:3] if bad else '')); drin.update(namen)
schieb('Platine von hinten',[n for n in P if n=='Platine' or n[:2] in('SW','RV')],[(0,d,0) for d in (0,.5,1,2,3,4,5,6,7,8,10,12,15,20)])
schieb('XLR-Buchsen von aussen',[n for n in P if n.startswith('XLR')],[(0,0,-d) for d in range(0,27,2)])
drin|={n for n in P if n.startswith('Mutter')}
schieb('Klinkenbuchsen von innen',[n for n in P if n.startswith('Klinke')],[(0,0,d) for d in (0,1,3,5,7,9)]+[(0,d,9) for d in (2,5,10,15,20,25)])
drin|={n for n in P if n.startswith(('Buchse','Ring'))}
schieb('Deckel von hinten, alles eingebaut',['Deckel'],[(0,d,0) for d in (0,.5,1,2,4,6,8,10)])
# 2. Kombibuchse: Weg mit Verschieben und Neigen suchen (0,5 mm und 2 Grad)
P=bau('--modelle='+MO)['parts']; D=2*g['LB']
def pts(sh,d):
    o=[]
    v,f=sh.val().tessellate(.1,.3); v=np.array([p.toTuple() for p in v]); f=np.array(f); A=v[f[:,0]];B=v[f[:,1]];C=v[f[:,2]]
    ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; r=np.random.default_rng(1); n=np.maximum(1,np.ceil(ar/d**2)).astype(int); i=np.repeat(np.arange(len(f)),n); a,b=r.random(len(i)),r.random(len(i)); m=a+b>1; a[m]=1-a[m]; b[m]=1-b[m]
    return np.vstack([v,A[i]+(B-A)[i]*a[:,None]+(C-A)[i]*b[:,None]])
K=pts(P['Buchse INPUT'],.7); K=K[np.unique(np.floor(K/.45).astype(int),axis=0,return_index=True)[1]]
hind=[bb(P[n]) for n in ('XLR SEND','XLR OUTPUT','Klinke SEND','Klinke OUTPUT','Mutter XLR SEND 1','Mutter XLR SEND 2')]
tol=.06; piv=np.array([39.1,72.])
def frei(st):
    y,z,w=st[0]*.5,st[1]*.5,math.radians(st[2]*2); c,sn=math.cos(w),math.sin(w); a=K[:,1]-piv[0]; b=K[:,2]-piv[1]; Y=piv[0]+a*c-b*sn+y; Z=piv[1]+a*sn+b*c+z; X=K[:,0]
    wand=(Z>68+tol)&(Z<70-tol)&(Y<66-tol)&(np.hypot(X-16,Y-39.1)>D/2+tol)
    if wand.any(): return False
    inn=Z<69
    if (inn&(Y<15.6)).any() or (inn&(Z<2-tol)&(Y<66)).any(): return False
    for h in hind:
        if ((X>h.xmin)&(X<h.xmax)&(Y>h.ymin)&(Y<h.ymax)&(Z>h.zmin)&(Z<h.zmax)).any(): return False
    return True
start=(0,0,0); melde(frei(start),'Kombibuchse passt in die Endlage'); Q=[(0,start)]; seen={start:None}; ziel=None; best=0
while Q and len(seen)<400000:   # Schritte statt Zeit, damit ein langsamer Rechner nichts aendert
    _,u=heapq.heappop(Q)
    if u[0]*.5>62: ziel=u; break          # ganz hinten heraus
    for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,-1,0),(-1,-1,0),(0,-1,1),(0,-1,-1),(1,-1,1),(1,-1,-1),(-1,-1,1),(-1,-1,-1)):
        v=tuple(a+b for a,b in zip(u,d))
        if v in seen or abs(v[2])>45 or v[1]>4 or v[1]<-140 or not -40<=v[0]<=130: continue
        if frei(v): seen[v]=u; heapq.heappush(Q,(-(v[0]*.5)+max(-22,v[1]*.5)*1.0+.05*abs(v[2]),v))
w=[]; u=ziel
while u: w.append(u); u=seen[u]
melde(bool(ziel),'Kombibuchse von innen durch %.1f mm'%D+(', groesste Neigung %d Grad'%max(abs(a[2])*2 for a in w) if w else ': kein Weg gefunden'))
print('ERGEBNIS:','laesst sich zusammenbauen' if not fehler else f'{fehler} Fehler'); sys.exit(bool(fehler))
