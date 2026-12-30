"""Zeichnet die Beschriftung aller Seiten in mm als SVG: python3 beschriftung.py ordner   (vorne, oben, unten, links, rechts; alles von aussen gesehen)
Dazu front_bild.svg und gehaeuse_bild.svg mit Bedienelementen und Buchsen als Ansicht."""
import sys
P=lambda *q:' '.join('%.3f,%.3f'%((x-42)/14,(y-42)/14) for x,y in q)
def t(s,x,y,g,extra=''): return f'<text x="{x:.3f}" y="{y:.3f}" font-size="{g:.3f}" text-anchor="middle" {extra}>{s}</text>'
def weg(c,*q,enden=(1,1)):
    o=f'<polyline points="{P(*q)}" fill="none" stroke="{c}" stroke-width=".64" stroke-linejoin="round"/>'
    for (x,y),k in zip((q[0],q[-1]),enden):
        if k: o+=f'<rect x="{(x-13.5-42)/14:.3f}" y="{(y-13.5-42)/14:.3f}" width="1.93" height="1.93" fill="{c}"/>'
    return o
G,DRY,WET='#4ade80','#fb923c','#38bdf8'
kreis=lambda x,y:f'<circle cx="{(x-42)/14:.3f}" cy="{(y-42)/14:.3f}" r=".71" fill="#1f1f1e" stroke="{G}" stroke-width=".4"/>'
# Gedruckt wird nur auf ebenen Flaechen: 3,9 mm Abstand zu den gebogenen Kanten oben und unten, seitlich beginnt die Front bei 2,3 mm.
# Links und rechts zwischen 44,4 und 54,4 mm von oben sitzen gebogene Laschen, dort 6,3 mm Abstand.
vorne=weg(G,(297,97),(297,518),(140,518),(140,813),(109,813),(109,828),enden=(0,0))+weg(G,(109,921),(109,942),(266,942),(266,967),enden=(0,0))
vorne+=weg(DRY,(328,97),(328,623),(483,623),(483,683),enden=(0,1))+weg(WET,(840,97),(840,623),(697,623),(697,683),enden=(0,1))+weg('#fff',(588,793),(588,905),(658,905),(658,967),enden=(1,0))
vorne+=f'<path d="M{P((84,836))}L{P((109,914))}" stroke="{G}" stroke-width=".64"/><path d="M{P((98,875))}L{P((167,875))}" stroke="{G}" stroke-width=".3" stroke-dasharray=".95 .65"/>'+kreis(109,828)+kreis(109,921)
vorne+=f'<polyline points="{P((471,157),(471,150),(820,150),(820,157))}" fill="none" stroke="#fff" stroke-width=".32"/>'
for s,x,y,g in (('INPUT',175,193,46),('0 dB',175,250,33),('−34 dB',175,432,33),('LINE',126,471,31),('MIC',233,471,31),('RETURN LEVEL',645.5,139,45),('FINE',546,190,34),('COARSE',749,190,34),('0 dB',749,250,33),('−20 dB',749,432,33),('PEDALS',751,471,29),('−37 dB',470,468,33),('−3 dB',622,468,33),('DRY',483,742,44),('WET',697,742,44),('SEND',224,805,44),('ON',290,856,35),('OFF',294,918,35)): vorne+=t(s,(x-42)/14,(y-42)/14,g/14)
# Pfeil zwischen LINE und MIC: Linie mit gefuellter Spitze auf halber Buchstabenhoehe
vorne+=f'<path d="M{P((168,460))}H{(188-42)/14:.3f}" stroke="#fff" stroke-width=".3" stroke-linecap="round"/><path d="M{P((186,453.5))}L{P((198,460))}L{P((186,466.5))}Z" fill="#fff" stroke="#fff" stroke-width=".12" stroke-linejoin="round"/>'
# Anschlaege von FINE: 150 Grad links und rechts von oben (300 Grad Drehweg laut Datenblatt)
for v in (-1,1): vorne+=f'<path d="M{36+v*6.2*.5:.3f} {21+6.2*.866:.3f}L{36+v*7.5*.5:.3f} {21+7.5*.866:.3f}" stroke="#fff" stroke-width=".45" stroke-linecap="round"/>'
# Oben und unten laufen die Linien ab der gebogenen Vorderkante weiter bis unter den Rand der Buchse
linie=lambda c,x,a,b:f'<path d="M{x} {a}V{b}" stroke="{c}" stroke-width=".64"/>'
# Namen stehen in einer Luecke der Linien, .9 mm Abstand ueber und unter der Schrift
def name(s,x,y,a,b,*L,g=4.4,rand=.9): return ''.join(linie(c,u,a,y-.716*g-rand)+linie(c,u,y+rand,b) for c,u in L)+t(s,x,y,g)
knick=lambda c,x,x2,y:f'<path d="M{x} 56.4V{y}H{x2:.3f}V64.1" fill="none" stroke="{c}" stroke-width=".64" stroke-linejoin="round"/>'
oben=name('INPUT',16,55.5,41.3,56.4,(G,14),(DRY,18))+name('RETURN',44,55.5,41.4,56.4,(WET,44))+knick(G,14,(297-42)/14,61.5)+knick(DRY,18,(328-42)/14,59)+knick(WET,44,(840-42)/14,59)
# Warnung hinter den Kombibuchsen, weit hinten, damit die PUSH-Hebel sie nicht verdecken, gilt fuer INPUT und RETURN
oben+=t('MIC / LINE LEVEL ONLY',30,4.5,2.7)+t('NO POWER AMP OUTPUTS · NO 48V',30,7.3,2.1)
unten=name('SEND',16,10.4,3.9,16.6,(G,16))+name('OUTPUT',44,10.4,3.9,16.6,('#fff',44))+linie(G,16,47.2,49.9)+linie('#fff',44,47.2,49.9)
# Hinweise dort, wo der Fehler passiert: 48 V kommen aus dem Geraet an SEND oder OUTPUT, und nur eine der beiden Buchsen darf benutzt werden
unten+=t('NO 48V',29,10.1,2.4)+''.join(t(a,30,y,2) for a,y in (('XLR OR',50.4),('JACK,',53),('NOT BOTH',55.6)))
links=t('INSERT BYPASS SWITCHER',0,0,4.75,'transform="translate(35.7 35) rotate(-90)"')
# Kurzanleitung auf der rechten Seite: Regel gross, Grund klein darunter
REGELN=(('NO 48V PHANTOM POWER','can damage connected gear'),('NO SPEAKER / POWER AMP OUTPUTS','burns the protection diodes'),('SEND, OUTPUT: BALANCED MONO INPUTS','otherwise hum or missing sound'),('SEND, OUTPUT: XLR OR JACK, NOT BOTH','48V would pass from one to the other'),('INPUT, RETURN: MONO SOURCES ONLY','with stereo cables vocals disappear'),('PEDALS ON RETURN: COARSE −20 dB','otherwise hum and thin sound'),('NEVER LIFT THE MAINS EARTH','danger of electric shock'))
l_=lambda s,x,y,g,w=700:f'<text x="{x}" y="{y:.2f}" font-size="{g}" font-weight="{w}">{s}</text>'
rechts=l_('BEFORE YOU CONNECT',11,8,3.6)+f'<path d="M11 9.6H63.5" stroke="#fff" stroke-width=".32"/>'+''.join(l_(a,11,14.6+i*8,2.5)+l_(b,11,17.7+i*8,2.3,400) for i,(a,b) in enumerate(REGELN))
seiten={'vorne':(60,70,vorne),'oben':(60,68,oben),'unten':(60,68,unten),'links':(68,70,links),'rechts':(68,70,rechts)}
for n,(w,h,s) in seiten.items(): open(f'{sys.argv[1]}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" fill="#fff" font-family="Arial,Liberation Sans,sans-serif" font-weight="700">{s}</svg>')

# ---------------------------------------------------------------- Ansichten
k=lambda x,y,r,c,e='':f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {e}/>'
hebel=lambda x,y,w=0:k(x,y,2.9,'#111')+k(x,y,2,'#a5a59d')+k(x,y,1.6,'#6a6a62')+f'<path transform="rotate({w} {x} {y})" d="M{x-.8} {y}L{x-1.1} {y-1.7}A1.1 1.1 0 0 1 {x+1.1} {y-1.7}L{x+.8} {y}Z" fill="#ecece8"/>'
teile=hebel(9.5,21)+hebel(50.5,21)+hebel(12,59.5)+hebel(39,49,-90)+k(36,21,5.5,'#0c0c0d','stroke="#55554f" stroke-width=".25"')+k(36,21,5.1,'#19191a')+'<rect x="35.5" y="15.95" width="1" height="3.3" fill="#f2f2ee"/>'
combo=lambda x,y=28.9:k(x-10,y-11.5,1.6,'#b4b4ac')+k(x+10,y+11.5,1.6,'#b4b4ac')+k(x,y,11.9,'#111','stroke="#8a8a84" stroke-width=".35"')+k(x,y,9.6,'#30302f')+k(x,y,4.6,'#8c8c84')+k(x,y,3.3,'#000')+k(x-6.6,y-2,1.3,'#000')+k(x+6.6,y-2,1.3,'#000')+k(x,y+6.9,1.3,'#000')
def aus(x):
    y=31.9; o=f'<rect x="{x-13}" y="{y-15.5}" width="26" height="31" rx="2.5" fill="#4b4b46" stroke="#8a8a84" stroke-width=".25"/>'+k(x-9.5,y-12,1.6,'#b4b4ac')+k(x+9.5,y+12,1.6,'#b4b4ac')+k(x,y,10.6,'#8f8f89')+k(x,y,8.8,'#1c1c1a')
    for a,b in ((-3.8,-1.2),(3.8,-1.2),(0,3.6)): o+=k(x+a,y+b,1.35,'#e5d189')
    return o+k(x,57.5,7.85,'#4b4b46','stroke="#8a8a84" stroke-width=".25"')+k(x,57.5,5,'#b4b4ac')+k(x,57.5,3.3,'#000')
schraube=lambda x,y:k(x,y,2.4,'#b4b4ac')+f'<path d="M{x-1.3} {y}h2.6M{x} {y-1.3}v2.6" stroke="#4b4b46" stroke-width=".5"/>'
naht=lambda h:''.join(f'<path d="M{x} 0V{h}" stroke="#000" stroke-width=".3"/>' for x in (2.15,57.85))   # Fuge zwischen Seite und Gehaeuse
schlitz=''.join(f'<rect x="{x}" y="{y}" width="3.9" height="1.5" fill="#000"/>' for x in (2.3,53.8) for y in (44.4,52.9))
def platte(w,h,s,ob=''): return f'<rect x=".1" y=".1" width="{w-.2}" height="{h-.2}" rx="2" fill="#1f1f1e" stroke="#0a0a0a" stroke-width=".35"/>{s}{ob}'
def bild(n,w,h,s,px): open(f'{sys.argv[1]}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{round(px*h/w)}" viewBox="0 0 {w} {h}" fill="#fff" font-family="Arial,Liberation Sans,sans-serif" font-weight="700"><rect width="100%" height="100%" fill="#e2e3de"/>{s}</svg>')
bild('front_bild',66,76,'<g transform="translate(3 3)">'+platte(60,70,naht(70)+schlitz+vorne,teile)+'</g>',924)
o=''
for x,y,n,w,h,q,ob in ((8,12,'Oben',60,68,naht(68)+oben,combo(16)+combo(44)+schraube(8,6.5)+schraube(52,6.5)),(8,92,'Vorne',60,70,naht(70)+schlitz+vorne,teile),(84,92,'Linke Seite',68,70,links,schraube(61.5,49.4)),(84,12,'Rechte Seite',68,70,rechts,schraube(6.5,49.4)),(8,174,'Unten',60,68,naht(68)+unten,aus(16)+aus(44)+schraube(30,61.5))):
    o+=f'<g transform="translate({x} {y})">{platte(w,h,q,ob)}<text x="0" y="-3" font-size="4" fill="#000">{n}</text><text x="{w}" y="-3" font-size="3.4" font-weight="400" text-anchor="end" fill="#555">{w} × {h} mm</text></g>'
bild('gehaeuse_bild',160,248,o,1024)
