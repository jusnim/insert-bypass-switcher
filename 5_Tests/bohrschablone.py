"""Bohrschablone 1:1 fuer Front, Oberseite und Unterseite: python3 bohrschablone.py aus.svg   (Masse wie gehaeuse_modell.py)"""
import sys
o=[]; W=297; H=210
def txt(x,y,t,s=2.6,a='middle',b=0,c='#000'): o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{s}" text-anchor="{a}" font-weight="{700 if b else 400}" fill="{c}">{t}</text>')
def hole(x,y,d,t='',dy=0): 
    o.append(f'<circle cx="{x}" cy="{y}" r="{d/2}" fill="none" stroke="#000" stroke-width=".2"/><path d="M{x-d/2-1.5} {y}h{d+3}M{x} {y-d/2-1.5}v{d+3}" stroke="#c00" stroke-width=".1"/>')
    if t: txt(x,y+d/2+3.4+dy,t,2.1)
def panel(X,Y,w,h,t,sub):
    o.append(f'<rect x="{X}" y="{Y}" width="{w}" height="{h}" rx="2" fill="none" stroke="#000" stroke-width=".25"/>'); txt(X,Y-6,t,4,'start',1); txt(X,Y-2,sub,2.4,'start')
txt(15,14,'Insert Bypass Switcher V19: Bohrschablone 1:1',5.5,'start',1)
txt(15,20,'Mit 100 % drucken, nicht „an Seite anpassen“. Alle Ansichten von außen. Maße in mm. Vor dem Bohren mit den echten Teilen prüfen.',2.8,'start')
X,Y=15,38; panel(X,Y,60,70,'Vorne','60 × 70')
for x,y,d,t in ((10.5,21,5.2,'INPUT Ø 5,2'),(31.5,21,8,'FINE Ø 8'),(49.5,21,5.2,'COARSE Ø 5,2'),(39,49,5.2,'SOURCE Ø 5,2'),(12,59.5,5.2,'SEND Ø 5,2')): hole(X+x,Y+y,d,t)
for i,(x,y) in enumerate(((6.4,12.6),(53.6,12.6),(6.4,41),(53.6,39.2))):
    o.append(f'<circle cx="{X+x}" cy="{Y+y}" r="2.5" fill="none" stroke="#06c" stroke-width=".2" stroke-dasharray=".8 .5"/>'); txt(X+x,Y+y+.8,f'H{i+1}',2,c='#06c')
txt(X,Y+75,'Blau: Abstandshalter M2,5 innen, 9 mm lang. H1 Metall, H2 bis H4 Kunststoff.',2.3,'start')
X=100; panel(X,Y,60,66,'Oben','60 × 66, Front ist unten')
for x,n in ((16,'INPUT'),(44,'RETURN')):
    y=66-37.1; hole(X+x,Y+y,23.8); txt(X+x,Y+y-3,n,3,b=1); txt(X+x,Y+y+5,'Ø 23,8',2.3)
    for a in (1,-1): hole(X+x-10*a,Y+y-11.5*a,3.2)
txt(X,Y+71,'Schraublöcher Ø 3,2: 20 × 23, oben links und unten rechts.',2.3,'start')
X=185; panel(X,Y,60,66,'Unten','60 × 66, Front ist oben')
for x,n in ((16,'SEND'),(44,'OUTPUT')):
    y=29.9; hole(X+x,Y+y,23.8); txt(X+x,Y+y-3,n,3,b=1); txt(X+x,Y+y+5,'Ø 23,8',2.3)
    for a in (1,-1): hole(X+x-9.5*a,Y+y-12*a,3.2)
    hole(X+x,Y+55.5,11.4); txt(X+x,Y+55.5+2.6,'Ø 11,4',2)
txt(X,Y+71,'Schraublöcher Ø 3,2: 19 × 24, oben links und unten rechts.',2.3,'start')
X,Y=15,128; o.append(f'<path d="M{X} {Y}h100M{X} {Y-2}v4M{X+50} {Y-1.5}v3M{X+100} {Y-2}v4" stroke="#000" stroke-width=".3"/>'); txt(X+50,Y+5,'Kontrollmaß: genau 100 mm',2.8)
R=[('Lochmitten','von links','Abstand'),('Vorne: INPUT','10,5','21 von oben'),('Vorne: FINE','31,5','21 von oben'),('Vorne: COARSE','49,5','21 von oben'),('Vorne: SOURCE','39','49 von oben'),('Vorne: SEND','12','59,5 von oben'),('Oben: Kombibuchsen','16 und 44','37,1 von der Front'),('Unten: XLR','16 und 44','29,9 von der Front'),('Unten: Klinke','16 und 44','55,5 von der Front')]
for i,r in enumerate(R):
    for x,t in zip((15,62,92),r): txt(x,144+i*5,t,3,'start',i==0)
open(sys.argv[1],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family="Arial,Liberation Sans,sans-serif"><rect width="100%" height="100%" fill="#fff"/>{"".join(o)}</svg>')
