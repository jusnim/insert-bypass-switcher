"""Zeichnet die Beschriftung aller Seiten in mm als SVG: python3 beschriftung.py ordner   (vorne, oben, unten, links, rechts; alles von aussen gesehen)
Dazu front_bild.svg und gehaeuse_bild.svg mit Bedienelementen und Buchsen als Ansicht."""
import sys
W,H,D=96,70,62                              # Aussenmasse wie in gehaeuse_modell.py
KO,XL,KL=(32,64),(35.1,60.9),(12.8,83.2)     # Mitte von links: Kombibuchsen, XLR, Klinken
YO,YX,YK=36.8,34.3,30.1                     # Mitte ab Front
U=lambda x:(x-42)/14+(W-60)/2                # Front: Zeichnung 60 breit in 1/14 mm, in der Mitte der Box
P=lambda *q:' '.join('%.3f,%.3f'%(U(x),(y-42)/14) for x,y in q)
def t(s,x,y,g,extra=''): return f'<text x="{x:.3f}" y="{y:.3f}" font-size="{g:.3f}" text-anchor="middle" {extra}>{s}</text>'
def weg(c,*q,enden=(1,1)):
    o=f'<polyline points="{P(*q)}" fill="none" stroke="{c}" stroke-width=".64" stroke-linejoin="round"/>'
    for (x,y),k in zip((q[0],q[-1]),enden):
        if k: o+=f'<rect x="{U(x-13.5):.3f}" y="{(y-13.5-42)/14:.3f}" width="1.93" height="1.93" fill="{c}"/>'
    return o
G,DRY,WET='#4ade80','#fb923c','#38bdf8'
kreis=lambda x,y:f'<circle cx="{U(x):.3f}" cy="{(y-42)/14:.3f}" r=".71" fill="#1f1f1e" stroke="{G}" stroke-width=".4"/>'
# Gedruckt wird nur auf ebenen Flaechen: 3,9 mm Abstand zu gebogenen Kanten, 6,3 mm neben den Laschen fuer die Deckelschrauben.
R=lambda mm:(mm-(W-60)/2)*14+42
vorne=weg(G,(297,97),(297,518),(140,518),(140,813),(109,813),(109,828),enden=(0,0))+weg(G,(109,921),(109,942),(R(XL[0]),942),(R(XL[0]),967),enden=(0,0))
vorne+=weg(DRY,(328,97),(328,623),(483,623),(483,683),enden=(0,1))+weg(WET,(840,97),(840,623),(697,623),(697,683),enden=(0,1))+weg('#fff',(588,793),(588,905),(R(XL[1]),905),(R(XL[1]),967),enden=(1,0))
vorne+=f'<path d="M{P((84,836))}L{P((109,914))}" stroke="{G}" stroke-width=".64"/><path d="M{P((98,875))}L{P((167,875))}" stroke="{G}" stroke-width=".3" stroke-dasharray=".95 .65"/>'+kreis(109,828)+kreis(109,921)
vorne+=f'<polyline points="{P((471,157),(471,150),(820,150),(820,157))}" fill="none" stroke="#fff" stroke-width=".32"/>'
for s,x,y,g in (('INPUT',175,193,46),('0 dB',175,250,33),('−34 dB',175,432,33),('LINE',126,471,31),('MIC',233,471,31),('RETURN LEVEL',645.5,139,45),('FINE',546,190,34),('COARSE',749,190,34),('0 dB',749,250,33),('−20 dB',749,432,33),('PEDALS',751,471,29),('−37 dB',470,468,33),('−3 dB',622,468,33),('DRY',483,742,44),('WET',697,742,44),('SEND',224,805,44),('ON',290,856,35),('OFF',294,918,35)): vorne+=t(s,U(x),(y-42)/14,g/14)
# Pfeil zwischen LINE und MIC: Linie mit gefuellter Spitze auf halber Buchstabenhoehe
vorne+=f'<path d="M{P((168,460))}H{U(188):.3f}" stroke="#fff" stroke-width=".3" stroke-linecap="round"/><path d="M{P((186,453.5))}L{P((198,460))}L{P((186,466.5))}Z" fill="#fff" stroke="#fff" stroke-width=".12" stroke-linejoin="round"/>'
# Anschlaege von FINE: 150 Grad links und rechts von oben (300 Grad Drehweg laut Datenblatt)
MF=36+(W-60)/2
for v in (-1,1): vorne+=f'<path d="M{MF+v*6.2*.5:.3f} {21+6.2*.866:.3f}L{MF+v*7.5*.5:.3f} {21+7.5*.866:.3f}" stroke="#fff" stroke-width=".45" stroke-linecap="round"/>'
# Oben und unten laufen die Linien ab der gebogenen Vorderkante weiter bis unter den Rand der Buchse
linie=lambda c,x,a,b:f'<path d="M{x} {a}V{b}" stroke="{c}" stroke-width=".64"/>'
# Namen stehen in einer Luecke der Linien, .9 mm Abstand ueber und unter der Schrift
def name(s,x,y,a,b,*L,g=4.4,rand=.9): return ''.join(linie(c,u,a,y-.716*g-rand)+linie(c,u,y+rand,b) for c,u in L)+t(s,x,y,g)
knick=lambda c,x,x2,y:f'<path d="M{x} {D-11.6:.1f}V{D-y:.1f}H{x2:.3f}V{D-3.9:.1f}" fill="none" stroke="{c}" stroke-width=".64" stroke-linejoin="round"/>'
# Oben: Deckel, von oben gesehen, Front ist unten
ob=D-YO+12.7; a,b=KO
yn,yk=round(D-12.5,1),round(D-11.6,1); oben=name('INPUT',a,yn,ob,yk,(G,a-2),(DRY,a+2))+name('RETURN',b,yn,ob,yk,(WET,b))+knick(G,a-2,U(297),6.5)+knick(DRY,a+2,U(328),9)+knick(WET,b,U(840),9)
# Warnung hinter den Kombibuchsen, damit die PUSH-Hebel sie nicht verdecken, gilt fuer INPUT und RETURN
oben+=t('MIC / LINE LEVEL ONLY · NO POWER AMP OUTPUTS · NO 48V',W/2,6.6,2.2)
# Unten: von unten gesehen, Front ist oben. Jede Linie teilt sich zu XLR und Klinke
unten=''
for n,c,x,k in (('SEND',G,XL[0],KL[0]),('OUTPUT','#fff',XL[1],KL[1])): unten+=name(n,x,10.4,3.9,YX-11.6,(c,x))+f'<path d="M{x} 15.5H{k}V{YK-9.1:.1f}" fill="none" stroke="{c}" stroke-width=".64" stroke-linejoin="round"/>'
# Hinweise dort, wo der Fehler passiert: 48 V kommen aus dem Geraet an SEND oder OUTPUT, und nur eine der beiden Buchsen darf benutzt werden
unten+=t('XLR OR JACK, NOT BOTH',W/2,YX+16.3,2.4)+t('NO 48V',W/2,YX+19.5,2.4)
links=t('INSERT BYPASS SWITCHER',0,0,4.5,f'transform="translate({D/2+1.7} {H/2}) rotate(-90)"')
# Kurzanleitung auf der rechten Seite: Regel gross, Grund klein darunter
REGELN=(('NO 48V PHANTOM POWER','can damage connected gear'),('NO SPEAKER / POWER AMP OUTPUTS','burns the protection diodes'),('SEND, OUTPUT: BALANCED MONO INPUTS','otherwise hum or missing sound'),('SEND, OUTPUT: XLR OR JACK, NOT BOTH','48V would pass from one to the other'),('INPUT, RETURN: MONO SOURCES ONLY','with stereo cables vocals disappear'),('PEDALS ON RETURN: COARSE −20 dB','otherwise hum and thin sound'),('NEVER LIFT THE MAINS EARTH','danger of electric shock'))
l_=lambda s,x,y,g,w=700:f'<text x="{x}" y="{y:.2f}" font-size="{g}" font-weight="{w}">{s}</text>'
rechts=l_('BEFORE YOU CONNECT',4.8,10,3.6)+f'<path d="M4.8 11.6H{D-6.3}" stroke="#fff" stroke-width=".32"/>'+''.join(l_(a,4.8,16.4+i*7.6,2.25)+l_(b,4.8,19.4+i*7.6,2.1,400) for i,(a,b) in enumerate(REGELN))
seiten={'vorne':(W,H,vorne),'oben':(W,D,oben),'unten':(W,D,unten),'links':(D,H,links),'rechts':(D,H,rechts)}
for n,(w,h,s) in seiten.items(): open(f'{sys.argv[1]}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" fill="#fff" font-family="Arial,Liberation Sans,sans-serif" font-weight="700">{s}</svg>')

# ---------------------------------------------------------------- Ansichten
k=lambda x,y,r,c,e='':f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {e}/>'
hebel=lambda x,y,w=0:k(x,y,2.9,'#111')+k(x,y,2,'#a5a59d')+k(x,y,1.6,'#6a6a62')+f'<path transform="rotate({w} {x} {y})" d="M{x-.8} {y}L{x-1.1} {y-1.7}A1.1 1.1 0 0 1 {x+1.1} {y-1.7}L{x+.8} {y}Z" fill="#ecece8"/>'
V=(W-60)/2; teile=hebel(V+9.5,21)+hebel(V+50.5,21)+hebel(V+12,59.5)+hebel(V+39,49,-90)+k(V+36,21,5.5,'#0c0c0d','stroke="#55554f" stroke-width=".25"')+k(V+36,21,5.1,'#19191a')+f'<rect x="{V+35.5}" y="15.95" width="1" height="3.3" fill="#f2f2ee"/>'
combo=lambda x,y=D-YO:f'<rect x="{x-6}" y="{y-16.6:.1f}" width="12" height="16" fill="#30302f"/>'+k(x-10,y-11.5,2.7,'#b4b4ac')+k(x+10,y+11.5,2.7,'#b4b4ac')+k(x,y,11.9,'#111','stroke="#8a8a84" stroke-width=".35"')+k(x,y,9.6,'#30302f')+k(x,y,4.6,'#8c8c84')+k(x,y,3.3,'#000')+k(x-6.6,y-2,1.3,'#000')+k(x+6.6,y-2,1.3,'#000')+k(x,y+6.9,1.3,'#000')
def aus(x,xk):
    y=YX; o=k(x-9.9,y-9.9,2.7,'#b4b4ac')+k(x+9.9,y+9.9,2.7,'#b4b4ac')+k(x,y,11.25,'#4b4b46','stroke="#8a8a84" stroke-width=".25"')+k(x,y,8.8,'#1c1c1a')
    for a,b in ((-3.8,-1.2),(3.8,-1.2),(0,3.6)): o+=k(x+a,y+b,1.35,'#e5d189')
    return o+k(xk,YK,8.7,'#4b4b46','stroke="#8a8a84" stroke-width=".25"')+k(xk,YK,5,'#2c2c2a')+k(xk,YK,3.3,'#000')
schraube=lambda x,y:k(x,y,2.4,'#b4b4ac')+f'<path d="M{x-1.3} {y}h2.6M{x} {y-1.3}v2.6" stroke="#4b4b46" stroke-width=".5"/>'
fuge=lambda x1,y1,x2,y2:f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#000" stroke-width=".3"/>'
def platte(w,h,s,ob=''): return f'<rect x=".1" y=".1" width="{w-.2}" height="{h-.2}" rx="2" fill="#1f1f1e" stroke="#0a0a0a" stroke-width=".35"/>{s}{ob}'
def bild(n,w,h,s,px): open(f'{sys.argv[1]}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{round(px*h/w)}" viewBox="0 0 {w} {h}" fill="#fff" font-family="Arial,Liberation Sans,sans-serif" font-weight="700"><rect width="100%" height="100%" fill="#e2e3de"/>{s}</svg>')
bild('front_bild',W+6,H+6,'<g transform="translate(3 3)">'+platte(W,H,fuge(0,2.15,W,2.15)+vorne,teile)+'</g>',1224)
o=''
schr_o=schraube(7.5,D-10)+schraube(W-7.5,D-10)
for x,y,n,w,h,q,ob in ((8,12,'Oben',W,D,oben,combo(KO[0])+combo(KO[1])+schr_o),(8,86,'Vorne',W,H,fuge(0,2.15,W,2.15)+vorne,teile),(118,86,'Linke Seite',D,H,fuge(0,2.15,D,2.15)+fuge(2.15,2.15,2.15,H)+links,''),(118,170,'Rechte Seite',D,H,fuge(0,2.15,D,2.15)+fuge(D-2.15,2.15,D-2.15,H)+rechts,''),(8,170,'Unten',W,D,fuge(0,D-2.15,W,D-2.15)+unten,aus(XL[0],KL[0])+aus(XL[1],KL[1]))):
    o+=f'<g transform="translate({x} {y})">{platte(w,h,q,ob)}<text x="0" y="-3" font-size="4" fill="#000">{n}</text><text x="{w}" y="-3" font-size="3.4" font-weight="400" text-anchor="end" fill="#555">{w} × {h} mm</text></g>'
bild('gehaeuse_bild',186,248,o,1190)
