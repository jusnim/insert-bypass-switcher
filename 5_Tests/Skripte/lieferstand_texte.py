"""Laeuft mit: python3 (System).  python3 lieferstand_texte.py [repo]
Sicherheits- und Aufbauangaben im Text, Schaltplan-Plus, Kabel der 3D-Ansicht gegen Neutrik-Zeichnungen (NCJ6FI-S 3102ST1728, NC3MD-L-1 3102St1016, ST-NMJ6HFD2)."""
import sys,os,re,subprocess,csv,glob
R=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); nf=0
def ck(ok,t,x=''): global nf; nf+=not ok; print(('ok     ' if ok else 'FEHLER ')+t,x)
rd=lambda f:open(R+'/'+f,encoding='utf8').read(); rm,d3,d5,an,sp=rd('README.md')+rd('3_Dokumentation/7_Nachbauen.md')+rd('3_Dokumentation/4_Gehaeuse.md')+rd('1_Bestellung/README.md')+rd('2_Quelldateien/README.md'),rd('3_Dokumentation/3_Geraete.md'),rd('3_Dokumentation/5_Schutzkonzept.md'),rd('2_Quelldateien/Gehaeuse/ansicht.html'),rd('2_Quelldateien/Platine/schaltplan_bild.py')
for t,s,q in (('README','| Phantomspeisung an einem angeschlossenen Mischpult oder Interface einschalten',rm),('README','Endstufen-Ausgänge an INPUT oder RETURN anschließen (NO POWER AMP OUTPUTS)',rm),('README','verbindet GND mit dem Gehäuse',rm),('README','4 blind self-clinching standoffs M2.5',rm),('README','**Erst bezahlen, wenn alle vier Punkte bestätigt sind.**',rm),('README','**G (Gehäuse) an SEND und RETURN bleibt frei.**',rm),('README','**TN, RN und SN an der Klinke bleiben frei.**',rm),('README','| 4 + 4 | Schraube und Mutter für die XLR-Buchsen',rm),('README','C2921532 (Schalter Nidec ATE2D-2M3-10-Z, vier pro Platine',rm),('README','--subtract-soldermask',rm),('Geräte','**Pedale immer mit COARSE −20 dB**',d3),('README','Gitarrenpedale immer mit COARSE −20 dB',rm),('Schutz','Die Box unterstützt keine 48 V',d5)): ck(s in q,f'{t}: {s}')
ck("T(m+14,y-10,'+'" in sp and 'cap(1250,1330,y)' in sp and "box(1330" in sp,'Schaltplan: Plus der Elkos auf der Buchsenseite')
ck('x=[[7.2,0],[-7.2,0],[.5,-7.1]],k=[[-6.51,-5.09],[-5.09,6.51],[6.51,-5.09]]' in an,'Ansicht: Kombi 1 rechts, 2 links, 3 vorn; S vorn links, T hinten links, R vorn rechts (von oben)')
ck('x=[[-3.8,0],[3.8,0],[0,3.8]],h=[6,18.7,12.35]' in an and 'X-8.1,45.8,h[i]' in an,'Ansicht: XLR 1 links, 2 rechts, 3 hinten; Klinke S unten, T oben, R Mitte, von hinten rechts')
# Einbau, Bedienung und Geraete: Saetze, deren Gegenteil die Box verdirbt
d4,d2=rd('3_Dokumentation/4_Gehaeuse.md'),rd('3_Dokumentation/8_Pegel.md')
for t,s in ((d3,'deren Ring nicht angeschlossen ist: Spitze auf Spitze, Schaft auf Schaft'),(d3,'Er steht auf **0 dB**'),(d3,'**−34 dB** ist nur für ein Line-Gerät'),(d3,'beide an Line-Eingänge (INPUT 0 dB) oder beide an Mikrofoneingänge (INPUT −34 dB)'),(d3,'| ca. 0,3 V | −34 dB | Mono-Klinke (TS)'),(d3,'**Rückkopplung vermeiden:**'),(d3,'**Keinen Stereo-Ausgang**'),
 (d5,'alle vier Buchsen abziehen und an SEND und an OUTPUT der Box jeweils Pin 2 und 3 zwei Sekunden mit Pin 1 verbinden'),(d2,'nicht dauerhaft lauter als +4 dBu'),(rm,'An INPUT oder RETURN einen Stereo-Ausgang (links/rechts'),(rm,'2. Höchstens 4 % Unterschied (bei 22 µF etwa 0,9 µF)'),(rm,'Jeweils nur eine Buchse benutzen'),(rm,'| ON | gibt das Original dauerhaft aus'),(rm,'Am linken Anschlag zeigt der Strich auf „−37 dB“, am rechten auf „−3 dB“'),
 (rm,'die PUSH-Taste zeigt nach hinten'),(rm,'der Riegel zeigt zur Front'),(rm,'die Stifte zeigen zur Front'),(rm,'Neutrik NC3MD-L-1'),(rm,'Abstandshalter sind **10 mm lang**'),(rm,'H1 (Schraubloch oben links'),(rm,'| Schraube für die Platine | M2,5 × 5 mm')): ck(s in t,'Text: '+s[:80])
# H1 verbindet beim Metallgehaeuse GND: blanker Ring 5 mm in Kupfer und Loetstopp beider Seiten
import zipfile
Z=zipfile.ZipFile(glob.glob(R+'/1_Bestellung/JLCPCB/gerber*.zip')[0])
for e in ('F_Cu.gtl','B_Cu.gbl','F_Mask.gts','B_Mask.gbs'):
    g=Z.read([n for n in Z.namelist() if n.endswith(e)][0]).decode(); ap={m[1]:float(m[2]) for m in re.finditer(r'%ADD(\d+)C,([\d.]+)',g)}; ck(sum(d>=4.99 for d in ap.values())==1,f'H1: blanker Ring 5 mm in {e}')
# 3D-Ansicht: Kippachsen, Drehsinn, Texte und Kabelenden; Quellen der Herstellermodelle
for s in ('bis=stand[n]*26*Math.PI/180',"SW1:[39,21,'z']",'p.rotation.y=dreh*Math.PI/180','Oben ON, unten OFF','[[16,[4.4,9.48,14.56]],[44,[39.44,44.52,49.6]]]','[[16,[19.5,24.58,29.66]],[44,[39.44,44.52,49.6]]]'): ck(s in an,'Ansicht: '+s)
lk=rd('2_Quelldateien/Gehaeuse/modelle_laden.sh'); ck(all(q in lk for q in ('14358/download/nc3md-l-1.stp','14412/download/nmj6hfd2.stp','ncj10fi-s.stp')),'richtige Neutrik-Modelle')
import tempfile; t=tempfile.mkdtemp(); q=[]
for p_,f in (('schaltung_testen.py','ergebnis_schaltung.md'),('szenarien_testen.py','ergebnis_szenarien.md')):
    subprocess.run(['python3',R+'/5_Tests/Skripte/'+p_,R+'/2_Quelldateien/Platine/insert_bypass_switcher_v22.kicad_pcb',t+'/'+f],capture_output=True); ck(open(t+'/'+f).read()==rd('5_Tests/Ergebnisse/'+f),f'{f} entspricht dem Programm')
print(f'ERGEBNIS: {nf} FEHLER'); sys.exit(bool(nf))
