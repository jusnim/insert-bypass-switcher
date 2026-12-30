# Insert Bypass Switcher

Diese passive Box schaltet ein Audiosignal zwischen Original (INPUT) und bearbeitetem Signal (RETURN) um. Das Original lässt sich dabei die ganze Zeit über SEND ausgeben, egal ob gerade DRY oder WET gewählt ist. Sie braucht keinen Strom. Pro Mono-Kanal wird eine Box gebaut.

Entstanden ist sie für Mikrofone, sie funktioniert aber auch mit Line-Geräten wie Keyboards, Effektgeräten und Mischpulten.

> **Stand V22 (30.12.2026):** am Rechner geprüft, aber noch nicht gebaut und nicht gemessen. **V22 ersetzt V21** und unterdrückt Brummen im WET-Weg deutlich besser: FINE ist jetzt ein einfaches Poti quer zwischen beiden Leitungen. Dafür endet FINE rechts bei −3 dB statt 0 dB, und C2 bis C5 werden nach der Lieferung kurz nachgemessen. Nicht mit Dateien älterer Versionen mischen.

<p>
  <img src="2_Bilder/front.png" alt="Frontplatte mit Schaltern, Regler und farbigem Signalweg" width="380">
</p>

## Signalweg

```mermaid
flowchart LR
    Quelle["Quelle<br/>Mikrofon oder Line"] -->|INPUT| Box[Insert Bypass Switcher]
    Box -->|OUTPUT| Ziel["Ziel<br/>z. B. Mischpult"]
    Box -->|"SEND: Original"| FX["Externe Bearbeitung<br/>z. B. Effektgerät oder Interface"]
    FX -->|"RETURN: bearbeitet"| Box
```

## Bedienung

| Element | Stellungen | Aufgabe |
|---|---|---|
| INPUT (SW5) | 0 dB, −34 dB LINE → MIC | **0 dB:** Signal geht unverändert durch, für Mikrofon → Mikrofoneingang und Line → Line-Eingang. **−34 dB:** nur wenn ein Line-Gerät an INPUT hängt, OUTPUT und SEND aber an Mikrofoneingängen |
| Umschalter (SW1) | DRY, WET | wählt, was am OUTPUT ankommt: DRY ist das Original von INPUT, WET das bearbeitete Signal von RETURN. Auf Platine und Schaltplan heißt er OUTPUT SOURCE mit INPUT und RETURN |
| SEND (SW3) | ON, OFF | ON gibt das Original dauerhaft aus, egal ob DRY oder WET gewählt ist. OFF legt SEND auf Masse |
| RETURN LEVEL COARSE (SW4) | 0 dB, −20 dB | senkt RETURN zusätzlich um etwa 20 dB |
| RETURN LEVEL FINE (RV1) | stufenlos | Pegel von RETURN fein, von −3 dB (rechts) bis etwa −37 dB (links), immer zusätzlich zu COARSE |

In Stellung WET mit SEND OFF kommt kein Ton, weil die Bearbeitung dann kein Signal erhält.

Ist DRY plötzlich viel leiser, SEND auf OFF stellen. Wird es wieder laut, hat das Kabel oder das Gerät an SEND einen Kurzschluss.

## Wichtig

- **Keine Phantomspeisung (48 V)** an den angeschlossenen Geräten einschalten. Kondensatormikrofone gehen nur mit einem [externen Speisegerät](3_Dokumentation/5_Schutzkonzept.md#48-v-phantomspeisung) vor INPUT. An manchen Mischpulten gilt der 48-V-Schalter für mehrere Kanäle gemeinsam.
- **Keine Endstufen-Ausgänge (NO POWER AMP OUTPUTS)** an INPUT oder RETURN: nie den Ausgang anschließen, an dem ein Lautsprecher ohne eigenen Verstärker hängt. Line-Ausgänge sind erlaubt, auch wenn sie sonst zu Aktivboxen führen. In Stellung 0 dB können ab etwa 17 V Spitze die Schutzdioden durchbrennen und heiß werden, und die Spannung erreicht die Geräte an SEND und OUTPUT.
- **OUTPUT nur an symmetrische Eingänge** (XLR oder Stereoklinke TRS). Insert-Buchsen am Mischpult sind trotz Stereoklinke unsymmetrisch und nicht geeignet. An einem unsymmetrischen Eingang wirken −34 dB und FINE kaum, und es kann brummen.
- **SEND und OUTPUT nicht an einen Stereo-Eingang (links/rechts) anschließen**, zum Beispiel an PC oder Recorder: In Mono verschwindet der Ton.
- **An SEND und an OUTPUT jeweils nur eine Buchse benutzen**, XLR oder Klinke. Beide sind direkt verbunden, 48 V von einem Gerät kämen sonst beim anderen an.
- An SEND und OUTPUT nur Stereo-Klinkenkabel (TRS) verwenden. Für Pedale siehe [Geräte](3_Dokumentation/3_Geraete.md#pedale).
- **INPUT und RETURN: keinen Stereo-Ausgang** (links/rechts, zum Beispiel PC, Handy oder Kopfhörer) mit einem Stereokabel anschließen, sonst verschwinden mittige Signale wie Gesang. Einen Adapter nehmen, der beide Kanäle zu Mono mischt oder sie in zwei Stecker trennt, und dann nur einen Kanal anschließen. Einen Mono-Stecker nicht direkt in die Stereo-Buchse stecken, er schließt den rechten Kanal kurz.
- **RETURN:** Gitarrenpedale immer mit COARSE −20 dB, sonst brummt es und der Ton wird leiser und dünner. Wie Mikrofon, Interface und Pedal zusammen angeschlossen werden, steht unter [Geräte](3_Dokumentation/3_Geraete.md#mikrofon-interface-und-pedal-zusammen). Line-Geräte mit −20 dB, wenn OUTPUT an einem Mikrofoneingang hängt. An einem Line-Eingang COARSE 0 dB und FINE weit rechts.
- Pin 1 von SEND und RETURN darf ein Metallgehäuse nicht berühren, sonst ist der Ground Loop Breaker überbrückt. Deshalb an diesen Buchsen den Gehäusekontakt (G) nicht mit Pin 1 verbinden und Kabel verwenden, deren Steckergehäuse nicht mit Pin 1 verbunden ist.
- Der Schutzleiter am Netzstecker bleibt immer angeschlossen. Die Box schützt nicht vor einem Stromschlag.

## Dateien

| Ordner | Inhalt |
|---|---|
| [`1_JLCPCB_Bestellung`](1_JLCPCB_Bestellung) | Gerber, Stückliste (BOM) und Bestückungspositionen (CPL) |
| [`2_Bilder`](2_Bilder) | Front, Gehäuse, Platine, Schaltplan |
| [`3_Dokumentation`](3_Dokumentation/README.md) | [Anforderungen](3_Dokumentation/1_Anforderungen.md), [Schaltung](3_Dokumentation/2_Schaltung.md), [Geräte](3_Dokumentation/3_Geraete.md), [Gehäuse](3_Dokumentation/4_Gehaeuse.md), [Alternativen](3_Dokumentation/6_Alternativen.md) |
| [`5_Schutzkonzept.md`](3_Dokumentation/5_Schutzkonzept.md) | was kaputtgehen kann und was dagegen hilft |
| [`4_Quelldateien`](4_Quelldateien) | KiCad-Platine und Python-Skript zum Erzeugen |
| [`5_Tests`](5_Tests) | Prüfprogramme für Schaltung, Bestelldaten und Gehäuse, mit Ergebnis für [Schaltung](5_Tests/ergebnis_schaltung.md), [Szenarien](5_Tests/ergebnis_szenarien.md) und [Ende zu Ende](5_Tests/ergebnis_ende_zu_ende.md) |
| [`6_Gehaeuse`](6_Gehaeuse) | 3D-Modell (STEP, STL), [Bohrschablone 1:1](6_Gehaeuse/bohrschablone_1zu1.pdf) und Beschriftung aller Seiten als Vektorgrafik |

## Schaltung und Platine

![Schaltplan](2_Bilder/schaltplan.png)

D5 bis D8 und R14 bis R17 schützen angeschlossene Geräte, falls doch einmal 48 V anliegen und kurzgeschlossen werden. Einzelheiten stehen im [Schutzkonzept](3_Dokumentation/5_Schutzkonzept.md).

![Platine, Vorder- und Rückseite](2_Bilder/platine.png)

Die Platine ist 54 × 64 mm groß, das [Gehäuse](2_Bilder/gehaeuse.png) 60 × 70 × 68 mm.

![3D-Modell, auseinandergezogen](2_Bilder/box_explosion.png)

## Nachbauen

### 1. Platine bei JLCPCB bestellen

JLCPCB bestückt alles außer den Buchsen.

1. **Lagerbestand prüfen:** C2921532 (Schalter Nidec ATE2D-2M3-10-Z, vier pro Platine, am 30.12.2026 waren es 26), C18213420 (Poti CTR R09542N0, eins pro Platine, 105), C344075 (Elkos C2 bis C5), C136889 (R1, R2) und C17887 (R18, R19). Andere Schalter passen nicht auf die Platine.
2. `gerber_v22.zip` hochladen, nicht entpacken. Einstellungen: 2 Lagen, 54 × 64 mm, FR-4, **1,6 mm dick**, 1 oz Kupfer. Farbe **grün**, Oberfläche HASL bleifrei (ENIG geht auch). Andere Farben schränken die Bestückung „Economic“ ein. Bietet JLCPCB Randstreifen oder Passlöcher an, „Added by JLCPCB“ wählen und Randstreifen später abbrechen.
3. Zuerst die kleinste Menge bestellen. Als Bestückung „Economic“ wählen, für „Standard“ ist die Platine zu klein.
4. Bestückung der **Oberseite (Top Side)** wählen, dann `stueckliste_bom_v22.csv` und `bestueckung_cpl_v22.csv` hochladen. **Keinen automatisch vorgeschlagenen Ersatz annehmen.**
5. In der Vorschau prüfen: Strich von D1 bis D4 und Plus von C2 bis C5 müssen zur Markierung auf der Platine passen: Plus bei C2 und C3 links, bei C4 und C5 unten. Schalter und Poti müssen in ihren Rechtecken liegen, die drei Stifte des Potis unten. Passt etwas nicht, das Teil in der Vorschau drehen und nicht so bestellen.
6. **Testgehäuse bei JLC3DP**, geht im selben Warenkorb: `6_Gehaeuse/gehaeuse.stl` und `6_Gehaeuse/deckel.stl` hochladen, Einheit mm, je ein Stück pro Box. Material Nylon (PA12, MJF oder SLS), kein sprödes Harz, weil sich die Schrauben ihr Gewinde selbst schneiden.

### 2. Weitere Teile (pro Box)

| Anzahl | Teil | Typ |
|---|---|---|
| 1 | Drehknopf für FINE | Same Sky **SPK-010A**, schwarz mit weißem Strich, 11 × 13,5 mm. Gibt es wie die Klinkenbuchsen bei Mouser |
| 2 | Kombibuchse für INPUT und RETURN | Neutrik NCJ6FI-S |
| 2 | XLR-Buchse für SEND und OUTPUT | Neutrik NC3MD-L-1 |
| 2 | Klinkenbuchse für SEND und OUTPUT | Neutrik NMJ6HFD2, vorne ganz aus Kunststoff. SEND darf das Metallgehäuse nicht berühren, deshalb keine Buchse mit Metallring nehmen |
| 4 | Schraube für die Kombibuchsen | Blechschraube 2,9 × 8 mm, Linsenkopf (kein Senkkopf), zum Beispiel Neutrik A-SCREW-1-8. Keine M3-Schraube |
| 4 + 4 | Schraube und Mutter für die XLR-Buchsen | M3 × 8 mm Senkkopf, Mutter M3. Nicht länger |
| 4 | Schraube für die Platine | M2,5 × 6 mm, Linsen- oder Zylinderkopf, kein Senkkopf |
| 2 | Schraube für den Deckel | M2,5 × 6 mm, Linsen- oder Zylinderkopf, kein Senkkopf |
| – | Kleinteile | Litze 0,25 bis 0,5 mm², etwa 3 m. Schrumpfschlauch. Kleber für Nylon, zum Beispiel Zweikomponenten-Epoxid |

Die Muttern der Klinkenbuchsen liegen bei. Beim Auspacken prüfen, ob auch die Scheiben dabei sind.

Reihenfolge: erst die Elkos ansehen und messen, dann die Kabel zu den Buchsen anlöten.

**Polung der Elkos ansehen:** Der dunkle Balken auf dem Elko ist Minus. Er muss bei C2 und C3 rechts und bei C4 und C5 oben liegen. Sonst die Platine nicht benutzen und bei JLCPCB reklamieren.

**Elkos messen, wichtig gegen Brummen:** C2 und C3 sollen gleich sein, der genaue Wert ist egal. Das geht mit einem Kapazitätsmessgerät direkt auf der bestückten Platine, solange keine Kabel angeschlossen sind.

1. C2 und C3 jeweils an den beiden Lötstellen des Elkos messen, danach C4 und C5. Ihre Namen sind vom Elko verdeckt: C2 (oben) und C3 (unten) liegen übereinander am rechten Rand, C4 (links) und C5 (rechts) nebeneinander über SEND, siehe [Bild der Platine](2_Bilder/platine.png).
2. Höchstens 4 % Unterschied (bei 22 µF etwa 0,9 µF): nichts tun.
3. Mehr Unterschied: Die Box funktioniert, kann aber etwas mehr brummen, in WET und bei SEND ON auch in DRY. Eine andere Platine nehmen oder einen der beiden Elkos tauschen.

### 3. In das Gehäuse einbauen

Zum Anpassen zuerst `6_Gehaeuse/gehaeuse.stl` und `deckel.stl` in Kunststoff drucken. Die [Bohrschablone](6_Gehaeuse/bohrschablone_1zu1.pdf) mit 100 % drucken und den Maßstab nachmessen.

**Welches Kabel an welchen Kontakt?** Die Zahlen 1, 2 und 3 stehen auf der Platine und an den XLR-Kontakten.

| Platine | Bedeutung | XLR NC3MD-L-1 | Klinke NMJ6HFD2 | Kombi NCJ6FI-S |
|---|---|---|---|---|
| 1 | Masse | 1 | S | 1 und S |
| 2 | Ton + | 2 | T | 2 und T |
| 3 | Ton − | 3 | R | 3 und R |

- INPUT und RETURN: je eine Kombibuchse. SEND und OUTPUT: von der Platine zur XLR-Buchse und von dort weiter zur Klinke.
- **TN, RN und SN an der Klinke bleiben frei.** Das sind Schaltkontakte, die sich beim Einstecken öffnen. Dort angelötet bleibt die Buchse stumm, obwohl sie ohne Stecker Durchgang hat.
- **So liegen die Kontakte der Klinke**, wenn sie eingebaut ist (Stifte zur Front) und du von hinten hineinschaust: **rechts** von unten nach oben S, R, T. Links liegen SN, RN, TN. Vor dem Löten nachmessen: Stereostecker einstecken, dann hat T Durchgang zur Spitze, R zum Ring und S zum Schaft.
- **G (Gehäuse) an SEND und RETURN bleibt frei.**

1. **Kabel an die Platine löten**, etwa 12 cm lang, Litze 0,25 bis 0,5 mm². Von hinten durchstecken, vorne verlöten. Sind Löcher beim Bestücken mit Zinn zugelaufen, vorher absaugen.
2. **Platine** von hinten einsetzen, alle vier Schrauben erst ansetzen, dann festziehen. Jetzt den Knopf aufstecken und die Platine dabei von hinten abstützen. Sind die Kombibuchsen drin, passt sie nicht mehr hindurch.
3. **Vor dem Kleben prüfen:** Bewegen sich alle vier Schalter und der Knopf frei? Danach kommt die Platine nur noch schwer heraus. Dann die **Muttern für die XLR-Buchsen innen festkleben**, solange noch Platz ist: Schraube von außen durchstecken, Mutter innen aufdrehen, mit einem Tropfen Kleber am Rand sichern, Schraube wieder heraus. Später kommt man an die beiden vorderen Muttern nicht mehr heran.
4. **XLR-Buchsen:** Kabel durch das große Loch nach außen ziehen, anlöten. Gleich drei weitere Kabel, etwa 10 cm lang, für die Klinke mit anlöten und nach innen führen. **Jetzt, vor dem Einsetzen,** Pin 1, 2 und 3 gegen die Lötpunkte der Platine messen (Abschnitt 4, erste Zeile), danach verdeckt die Buchse sie. Dann die Buchse von außen einsetzen und anschrauben, der Riegel zeigt zur Front. Löst sich eine Mutter vom Kleber, mit einer Spitzzange halten.
5. **Klinkenbuchsen** verdrahten und von innen einsetzen, die Stifte zeigen zur Front. Ihre Mitte liegt 57,5 mm hinter der Front. Die Kunststoffmuttern haben Schlüsselweite 15 mm und werden handfest angezogen. Zwischen Stiften und hinterer XLR-Schraube sind nur etwa 0,5 mm Platz: Stifte mit Schrumpfschlauch isolieren, **auch den freien Stift SN**, der liegt am nächsten. Keine längeren Schrauben nehmen.
6. **Kombibuchsen** verdrahten. **Jetzt, vor dem Einsetzen,** beide genauso gegen die Lötpunkte der Platine messen, danach kommt man kaum noch heran. Dann von innen einsetzen, die PUSH-Taste zeigt nach hinten: etwa 30° neigen, zuerst die PUSH-Taste durch das Loch schieben, dann gerade stellen und von oben anschrauben.
7. **Restliche Messungen** aus Abschnitt 4, danach den Deckel gerade von hinten aufschieben und seitlich anschrauben. Der breite Steg gehört nach oben.

- **Testgehäuse aus Kunststoff:** Die vier Abstandshalter sind schon mitgedruckt. Die Schrauben schneiden sich ihr Gewinde selbst, also nur handfest anziehen. Ist ein Loch zu eng, aufbohren: Pfosten innen 2,1 mm, Schraublöcher der Buchsen 3,2 mm, Löcher der Schalterhebel 5,8 mm (klemmt ein Hebel trotzdem: bis 6 mm), Loch von FINE 8 mm. Pulverreste vom Druck vorher aus den Pfosten entfernen. Das gedruckte Gehäuse ist nicht beschriftet, die Bedeutung der Schalter zeigt das [Bild der Front](2_Bilder/front.png).
- **Metallgehäuse:** Abstandshalter **10 mm lang, rund, höchstens 5 mm Durchmesser**, sonst stößt der bei H4 an C2. Am Schraubloch oben links (H1, blanker Ring, hinten mit CHASSIS beschriftet) einen **aus Metall**, er verbindet GND mit dem Gehäuse. Die Kontaktstelle muss blank sein. An den drei anderen Löchern Abstandshalter und Schrauben **aus Kunststoff**.
- Das Poti wird nicht mit der Front verschraubt. Das Gewinde steckt nur im 8-mm-Loch.
- Knopf FINE: die flache Seite der Bohrung auf die flache Seite der Achse stecken und aufdrücken. Er passt nur in einer Stellung und soll **etwa 1 mm Abstand zur Front** behalten (beim Metallgehäuse 1,5 mm). Das Gewinde des Potis steht etwas vor der Front, der Knopf darf es nicht berühren. Schleift er, etwas weiter herausziehen. Am linken Anschlag zeigt der Strich auf „−37 dB“, am rechten auf „−3 dB“.
- Kabel an der Platine gegen Zug sichern.
- **Aufstellen:** SEND und OUTPUT gehen nach unten heraus. Mit eingesteckten Kabeln die Box auf die Rückseite legen, Front nach oben, und die Kabel gegen Zug sichern. Winkelstecker an den Klinken zur Seite drehen, nicht nach hinten.
- **Reparatur:** Zum Ausbauen der Platine den Knopf abziehen, dann Kombi-, Klinken- und XLR-Buchsen herausnehmen (Kabel ablöten) und die beiden vorderen geklebten XLR-Muttern lösen, die hinteren können bleiben. Vorher lässt sich die Platine nur wenige Millimeter bewegen. Nicht mit Gewalt ziehen, sonst reißen Lötstellen.

### 4. Vor dem ersten Anschließen messen

Mit dem Multimeter, ohne angeschlossene Geräte.

| Messung | Stellung | Soll |
|---|---|---|
| Jede Buchse, Pin 1, 2 und 3 gegen Lötpunkt 1, 2 und 3 auf der Platine, **jeweils vor dem Einsetzen** (Abschnitt 3, Schritt 4 und 6) | beliebig | 0 Ω, richtig zugeordnet |
| INPUT und RETURN: Klinkenkontakte S, T und R gegen Pin 1, 2 und 3 derselben Buchse, **vor dem Einsetzen** (Abschnitt 3, Schritt 6) | beliebig | 0 Ω: S an 1, T an 2, R an 3 |
| Pin 1 RETURN gegen Pin 1 INPUT | beliebig | 100 Ω |
| Nur beim Metallgehäuse: Pin 1 SEND gegen Gehäuse | beliebig | 100 Ω, nicht 0 Ω |
| Klinke SEND und OUTPUT **mit eingestecktem Stereokabel**: Spitze, Ring, Schaft am freien Kabelende gegen XLR Pin 2, 3, 1 derselben Buchse | beliebig | 0 Ω. Sonst sind TN, RN, SN statt T, R, S angelötet |
| SEND und OUTPUT, Pin 1, 2 und 3 untereinander | beliebig | kein dauerhafter Durchgang |
| Alle vier Buchsen, Pin 1, 2 und 3, jede Buchse gegen jede andere, außer Pin 1 gegen Pin 1 | DRY, SEND ON | überall über 1 kΩ. Weniger bedeutet eine Lötbrücke |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, DRY | 7,2 kΩ |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, WET | 13,0 kΩ |
| INPUT Pin 2 gegen Pin 3 | INPUT −34 dB | 9,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE rechts | 28,7 kΩ (±2 kΩ) |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE links | 20,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE Mitte | etwa 22 kΩ. Bei etwa 25 kΩ ist es ein lineares Poti (B103), also das falsche |

## Platine neu erzeugen

`platine_erzeugen.py` nutzt die Python-Schnittstelle `pcbnew` von KiCad. Die vorliegenden Daten stammen aus KiCad 7.0.11. Das Skript erwartet die Footprints unter `/usr/share/kicad/footprints/` (Linux).

```bash
mkdir -p build && cd build
python3 ../4_Quelldateien/platine_erzeugen.py
cd ..
```

Es schreibt die KiCad-Platine, `bestueckung_cpl_v22.csv` und den Prüfbericht `drc.rpt` in den aktuellen Ordner. Nach Änderungen an Bauteilen sucht `--suche` neue Leiterbahnen, das dauert mehrere Minuten. `platine_bild.py <platine> <bild.png>` erzeugt das Bild der Platine, `schaltplan_bild.py <bild.svg>` den Schaltplan. Danach die Gerber-Dateien neu exportieren und alle Dateien aus `gerber` außer `.gbrjob` als `gerber_v22.zip` packen. Platine, ZIP und CPL gehören immer zusammen, sonst meldet `bestelldaten_testen.py` einen Fehler:

```bash
P=build/insert_bypass_switcher_v22.kicad_pcb
mkdir -p build/gerber
kicad-cli pcb export gerbers -o build/gerber/ --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts $P
kicad-cli pcb export drill -o build/gerber/ --format excellon --excellon-separate-th $P
```

## Am Rechner prüfen

```bash
P=4_Quelldateien/insert_bypass_switcher_v22.kicad_pcb
mkdir -p build
python3 5_Tests/schaltung_testen.py $P build/bericht.md
python3 5_Tests/szenarien_testen.py $P build/szenarien.md      # alle Geräte in allen Stellungen, Aufbaufehler
python3 5_Tests/bestelldaten_testen.py $P 1_JLCPCB_Bestellung
python3 5_Tests/ende_zu_ende_testen.py . --wav=build            # ganze Kette von den Bestelldateien bis zum Ton, mit Hörproben
python3 5_Tests/lieferstand_luecken.py                         # Aufdruck, Gerber, Stückliste, Bilder
python3 5_Tests/lieferstand_zahlen.py                          # Zahlen der Doku nachgerechnet
python3 5_Tests/lieferstand_texte.py                           # Warnungen und Berichte
python3 5_Tests/platine_lesen.py $P build/platine.json
python3 5_Tests/gehaeuse_modell.py build/platine.json build/gehaeuse
python3 5_Tests/passung_testen.py build/platine.json            # Maße, Toleranzen, Bohrschablone
python3 5_Tests/lieferstand_mechanik.py                        # Druckdateien, Bohrschablone als Bild
python3 5_Tests/bohrschablone.py build/bohrschablone.svg
```

Nötig sind KiCad 7, numpy und ngspice, für das Gehäuse zusätzlich `cadquery`, `pdftotext` und `pdftoppm` (Paket poppler-utils), für `lieferstand_*.py` auch `trimesh`, `pillow` und `rsvg-convert` (Paket librsvg2-bin). `beschriftung.py <ordner>` (der Ordner muss vorhanden sein) zeichnet die Beschriftung und die Bilder von Front und Gehäuse als SVG.

Drehbare 3D-Ansicht mit den Originalmodellen der Hersteller (`ansicht.html` öffnen, sie lädt `modell.js` aus demselben Ordner):

```bash
sh 5_Tests/modelle_laden.sh build/modelle
python3 5_Tests/ansicht_bauen.py build/platine.json 2_Bilder/platine.png build/modelle build/modell.js
python3 5_Tests/einbau_testen.py build/platine.json build/modelle   # lassen sich alle Teile einsetzen?
cp 5_Tests/ansicht.html build/
```

Dafür sind zusätzlich `trimesh`, `pillow`, `curl` und `rsvg-convert` (Paket librsvg2-bin) nötig. Die Herstellermodelle gehören Neutrik und liegen deshalb nicht im Repository.

## Offen

- [ ] Vor dem Bestellen den Lagerbestand von C17887 (R18, R19), C136889 (R1, R2), C344075 (C2 bis C5), C2921532 (Schalter, vier pro Platine) und C18213420 (Poti) bei JLCPCB prüfen
- [ ] Am ersten Aufbau nach Gehör prüfen, ob FINE bei COARSE 0 dB unter −15 dB fein genug regelt
- [ ] Platine in Originalgröße ausdrucken und mit echten Teilen vergleichen
- [ ] Einen Kanal bauen und messen
- [ ] Testgehäuse in 3D drucken und alle Teile probeweise einsetzen
- [ ] JLCCNC nach mehrfarbigem Druck auf gebogenem Blech fragen
