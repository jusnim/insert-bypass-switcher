"""Zeichnet die Beschriftung aller Seiten in mm als SVG: python3 beschriftung.py ordner   (vorne, oben, unten, links; alles von aussen gesehen)"""
import sys
P=lambda *q:' '.join('%.3f,%.3f'%((x-42)/14,(y-42)/14) for x,y in q)
def t(s,x,y,g,extra=''): return f'<text x="{x:.3f}" y="{y:.3f}" font-size="{g:.3f}" text-anchor="middle" {extra}>{s}</text>'
def weg(c,*q,enden=(1,1)):
    o=f'<polyline points="{P(*q)}" fill="none" stroke="{c}" stroke-width=".64" stroke-linejoin="round"/>'
    for (x,y),k in zip((q[0],q[-1]),enden):
        if k: o+=f'<rect x="{(x-13.5-42)/14:.3f}" y="{(y-13.5-42)/14:.3f}" width="1.93" height="1.93" fill="{c}"/>'
    return o
G,B,O='#4ade80','#38bdf8','#fb923c'
kreis=lambda x,y:f'<circle cx="{(x-42)/14:.3f}" cy="{(y-42)/14:.3f}" r=".71" fill="#1f1f1e" stroke="{G}" stroke-width=".4"/>'
vorne=weg(G,(238,70),(238,102),(325,102),(325,518),(109,518),(109,828),enden=(1,0))+weg(G,(109,921),(109,956),(266,956),(266,994),enden=(0,1))
vorne+=weg(B,(294,70),(356,70),(356,623),(451,623),(451,683))+weg(O,(658,70),(840,70),(840,623),(720,623),(720,683))+weg('#fff',(588,793),(588,956),(658,956),(658,994))
vorne+=f'<path d="M{P((75,836))}L{P((109,914))}" stroke="{G}" stroke-width=".64"/><path d="M{P((94,875))}L{P((173,875))}" stroke="{G}" stroke-width=".3" stroke-dasharray=".95 .65"/>'+kreis(109,828)+kreis(109,921)
vorne+=f'<polyline points="{P((401,152),(401,143),(818,143),(818,152))}" fill="none" stroke="#fff" stroke-width=".32"/>'
for s,x,y,g in (('INPUT',189,193,46),('0 dB / MIC',189,250,33),('−34 dB / LINE',189,432,33),('RETURN LEVEL',606,131,47),('FINE',476,189,36),('COARSE',735,189,36),('0 dB',735,250,33),('−20 dB',735,432,33),('−',403,470,47),('0 dB',552,468,33),('OUTPUT SOURCE',588,581,44),('INPUT',451,742,40),('RETURN',719,742,40),('SEND',210,805,44),('ON',290,856,35),('OFF',294,918,35)): vorne+=t(s,(x-42)/14,(y-42)/14,g/14)
seiten={'vorne':(60,70,vorne),'oben':(60,66,t('INPUT',16,66-14.4,4.4)+t('RETURN',44,66-14.4,4.4)),'unten':(60,66,t('SEND',16,11.9,4.4)+t('OUTPUT',44,11.9,4.4)),'links':(66,70,t('INSERT BYPASS SWITCHER',0,0,4.75,'transform="translate(34.7 35) rotate(-90)"'))}
for n,(w,h,s) in seiten.items(): open(f'{sys.argv[1]}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}" fill="#fff" font-family="Arial,Liberation Sans,sans-serif" font-weight="700">{s}</svg>')
