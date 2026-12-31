"""Laesst sich die Box zusammenbauen? Schiebt alle Teile am 3D-Modell in der Reihenfolge der Anleitung hinein.   (braucht cadquery)
python einbau_testen.py platine.json [--modelle=ordner] [--toleranz=-0.3]
--modelle: Originalmodelle aus modelle_laden.sh statt vereinfachter Koerper; --toleranz: Loecher und Spalte so viel enger"""
import cadquery as cq,numpy as np,sys
from gemeinsam import *
melde=Pruefer(); g=modell(sys.argv[1],*sys.argv[2:]); P=g['parts']; bb=lambda s:s.val().BoundingBox(); drin={'Gehaeuse'}|{n for n in P if n.startswith('Abst')}
def vol(s,b):
    u,v=bb(s),bb(P[b])
    if not all(getattr(u,k+'min')<getattr(v,k+'max')-.01 and getattr(v,k+'min')<getattr(u,k+'max')-.01 for k in 'xyz'): return 0
    return sum(o.Volume() for o in s.intersect(P[b]).vals())
ZELLE=.15; _hoehe={}
def hoehe(n,achse,oben,ver=(0,0,0),bis=1e9):
    """Hoechster oder tiefster Punkt des Teils je Gitterzelle quer zur Achse, aus dicht verteilten Punkten der Oberflaeche"""
    k=(n,achse,oben,ver,bis)
    if k in _hoehe: return _hoehe[k]
    v,f=P[n].val().tessellate(.03,.2); v=np.array([p.toTuple() for p in v]); f=np.array(f); A,E1,E2=v[f[:,0]],v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]; fl=np.linalg.norm(np.cross(E1,E2),axis=1)/2
    z=np.ceil(fl/(ZELLE*.6)**2).astype(int)+3; r=np.random.default_rng(1); i=np.repeat(np.arange(len(f)),z); a,b=r.random((2,len(i))); m=a+b>1; a[m]=1-a[m]; b[m]=1-b[m]; q=np.vstack([v,A[i]+E1[i]*a[:,None]+E2[i]*b[:,None]])+ver; q=q[q[:,achse]<bis]
    u,w=[x for x in range(3) if x!=achse]; H=np.full((1200,1200),-1e9 if oben else 1e9); (np.maximum if oben else np.minimum).at(H,(((q[:,u]+20)/ZELLE).astype(int),((q[:,w]+20)/ZELLE).astype(int)),q[:,achse]); _hoehe[k]=H; return H
def schieb(t,namen,achse,ver=(0,0,0),weg=None):
    """Teile kommen geradeaus herein, von hinten (Achse 1) oder von oben (Achse 2). Frei ist der ganze Weg, wenn in keiner Zelle etwas Eingebautes hoeher liegt als die Unterseite des neuen Teils.
    Gemeldet wird ab 3 x 3 Zellen, das sind 0,45 mm. Kleinere Beruehrungen in der Endlage prueft gehaeuse_modell.py genau.
    ver: Lage beginnt um so viel verschoben; weg: nur so weit wird geschoben"""
    assert namen; bad=[]
    for a in namen:
        U=hoehe(a,achse,False,ver); ende=1e9 if weg is None else getattr(bb(P[a]),'xyz'[achse]+'max')+weg
        for b in drin:
            feder=.9 if g['MOD'] and a.startswith('XLR') and b=='Gehaeuse' else .1   # Massefeder der XLR-Buchse drueckt aufs Blech
            K=hoehe(b,achse,True,bis=ende)>U+feder; K3=np.lib.stride_tricks.sliding_window_view(K,(3,3)).all((2,3)) if K.any() else K
            if K3.any(): bad.append((a,b,f'{int(K3.sum())} Zellen'))
    melde(not bad,t+(f' {bad[:4]}' if bad else f' ({len(namen)} Teile gegen {len(drin)})')); drin.update(namen)
vorn=[n for n in P if n=='Platine' or n in g['D']['pos']]; hinten=[n for n in P if n not in vorn and (n=='Buchsenplatine' or n in g['DB']['pos'] or n.endswith(' hinten') or n.startswith(('Buchse ','XLR','Klinke')))]
ZUR=20   # so weit hinter der Endlage wird die Schalterplatine von oben hineingesenkt, die Lasche hinten unten ist sonst im Weg
schieb('Schalterplatine senkrecht von oben hineinsenken',vorn,2,(0,ZUR,0)); drin-=set(vorn); schieb(f'Schalterplatine {ZUR} mm nach vorn schieben',vorn,1,weg=ZUR)
drin.update(n for n in P if n.startswith('Schraube Platine'))
HUB=50   # so viel hoeher kommt die Buchsenplatine von hinten herein, damit die Klinken ueber die seitlichen Laschen gehen
schieb(f'Buchsenplatine mit allen sechs Buchsen {HUB} mm hoeher von hinten',hinten,1,(0,0,HUB)); drin-=set(hinten); schieb('Buchsenplatine gerade nach unten senken',hinten,2)
KA=HERST['kabel']; STEIF=KA['versteifung']+KA['versteifung_toleranz']
for r in ('J1','J2'):   # beide Folienkabel stecken dabei schon: vorderer Stecker, gerade zum Schlitz, schraeg zum hoeheren Schlitz der Buchsenplatine, hinterer Stecker
    a,b=next(q for q in g['D']['schlitze'] if q[0][0]<g['D']['pos'][r][0]<q[1][0]); zs=g['PZ']((a[1]+b[1])/2); lg=sum(zs-g['PZ'](q['pos'][r][1]) for q in (g['D'],g['DB']))+2*g['PCB']+np.hypot(HUB,g['YC0']-g['Y1'])
    melde(KA['laenge']-KA['laenge_toleranz']-lg>=GRENZ['kabel_zug'],f'Folienkabel {r} bleibt beim Einsetzen gesteckt: braucht {lg:.0f} von mindestens {KA["laenge"]-KA["laenge_toleranz"]} mm')
    # Einstecken an der noch losen Platine: das steife Ende kommt gerade von oben, Finger und Riegel kommen von der Bestueckungsseite heran
    for n,wer,y0,y1 in ((r,vorn,-40,g['Y0']),(r+' hinten',hinten,g['YC1'],g['YC1']+60)):
        q=bb(P[n]); xm=q.center.x; s=g['B'](xm-KA['breite']/2-GRENZ['kabel_frei'],xm+KA['breite']/2+GRENZ['kabel_frei'],y0,y1,q.zmin,q.zmax+STEIF); weg=[k for k in wer if k not in (n,'Platine','Buchsenplatine') and vol(s,k)>.01]
        melde(not weg,f'{n}: steifes Kabelende ({STEIF} mm) laesst sich gerade einstecken, von der Bestueckungsseite ist alles frei'+(f' {weg}' if weg else ''))
drin.update(k for k in P if k.startswith(('Ring','Scheibe')))
drin.update(n for n in P if n.startswith('Schraube XLR'))
schieb('Deckel gerade von oben ueber die Kombibuchsen',['Deckel'],2)
# Werkzeug: gerader Schraubendreher (6 mm) vor jedem Schraubenkopf, Steckschluessel fuer die Klinkenmuttern
drin.update(P); SD=3.0
def frei(name,s,ohne): return [(name,b) for b in P if b not in ohne and vol(s,b)>.05]
zu=[]
for n in P:
    if not n.startswith('Schraube'): continue
    b=bb(P[n]); c=b.center
    if n.startswith('Schraube Platine'): s=g['Cy'](c.x,c.z,b.ymax,b.ymax+60,SD); ohne=set(hinten)|{'Deckel',n}|{k for k in P if k.startswith(('Schraube Deckel','Schraube INPUT','Schraube RETURN','Schraube XLR'))}   # vor der Buchsenplatine angeschraubt
    elif n.startswith('Schraube XLR'): s=g['Cz'](c.x,c.y,b.zmin-60,b.zmin,SD); ohne={n}
    elif n.startswith('Schraube Deckel hinten'): s=g['Cy'](c.x,c.z,b.ymax,b.ymax+60,SD); ohne={n}
    else: s=g['Cz'](c.x,c.y,b.zmax,b.zmax+60,SD); ohne={n}
    zu+=frei(n,s,ohne)
melde(not zu,'an jede Schraube kommt ein gerader Schraubendreher heran'+(f' {zu[:4]}' if zu else ''))
ab=min(P['Ring Klinke '+n].val().distance(P[k].val()) for n in ('SEND','OUTPUT') for k in P if k.startswith(('XLR','Schraube XLR'))); melde(ab>=GRENZ['schluessel_klinke'],f'Klinkenmuttern: {ab:.1f} mm Platz fuer einen Steckschluessel')
melde.ende('laesst sich zusammenbauen')
