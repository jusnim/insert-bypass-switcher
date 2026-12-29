# Insert Bypass Switcher

Diese passive Box schaltet ein Audiosignal zwischen Original (INPUT) und bearbeitetem Signal (RETURN) um. Das Original lässt sich dabei die ganze Zeit über SEND ausgeben, egal ob gerade DRY oder WET gewählt ist. Sie braucht keinen Strom. Pro Mono-Kanal wird eine Box gebaut.

Entstanden ist sie für Mikrofone, sie funktioniert aber auch mit Line-Geräten wie Keyboards, Effektgeräten und Mischpulten.

> **Stand V22 (30.12.2026):** am Rechner geprüft, aber noch nicht gebaut und nicht gemessen. **V22 ersetzt V21** und unterdrückt Brummen im WET-Weg deutlich besser: FINE ist jetzt ein einfaches Poti quer zwischen beiden Leitungen. Dafür endet FINE rechts bei −2 dB statt 0 dB, und C2 bis C5 werden nach der Lieferung kurz nachgemessen. Nicht mit Dateien älterer Versionen mischen.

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
| INPUT (SW5) | 0 dB, −34 dB LINE → MIC | **0 dB:** Signal geht unverändert durch, für Mikrofon → Mikrofoneingang und Line → Line-Eingang. **−34 dB:** nur wenn ein Line-Gerät an INPUT hängt, OUTPUT oder SEND aber an einem Mikrofoneingang |
| Umschalter (SW1) | DRY, WET | wählt, was am OUTPUT ankommt: DRY ist das Original von INPUT, WET das bearbeitete Signal von RETURN. Auf Platine und Schaltplan heißt er OUTPUT SOURCE mit INPUT und RETURN |
| SEND (SW3) | ON, OFF | ON gibt das Original dauerhaft aus, egal ob DRY oder WET gewählt ist. OFF legt SEND auf Masse |
| RETURN LEVEL COARSE (SW4) | 0 dB, −20 dB | senkt RETURN zusätzlich um etwa 20 dB |
| RETURN LEVEL FINE (RV1) | stufenlos | Pegel von RETURN fein, von −2 dB (rechts) bis mindestens −26 dB (links), immer zusätzlich zu COARSE |

In Stellung WET mit SEND OFF kommt kein Ton, weil die Bearbeitung dann kein Signal erhält.

## Wichtig

- **Keine Phantomspeisung (48 V)** an den angeschlossenen Geräten einschalten. Kondensatormikrofone gehen nicht. An manchen Mischpulten gilt der 48-V-Schalter für mehrere Kanäle gemeinsam.
- **Keine Endstufen-Ausgänge (NO POWER AMP OUTPUTS)** an INPUT oder RETURN: nie den Ausgang anschließen, an dem ein Lautsprecher ohne eigenen Verstärker hängt. Line-Ausgänge sind erlaubt, auch wenn sie sonst zu Aktivboxen führen. In Stellung 0 dB können ab etwa 17 V Spitze die Schutzdioden durchbrennen und heiß werden, und die Spannung erreicht die Geräte an SEND und OUTPUT.
- An SEND und OUTPUT nur Stereo-Klinkenkabel (TRS) verwenden. Für Pedale siehe [Geräte](3_Dokumentation/3_Geraete.md#pedale).
- **RETURN:** Pedale immer mit COARSE −20 dB. Line-Geräte mit −20 dB, wenn OUTPUT an einem Mikrofoneingang hängt. An einem Line-Eingang COARSE 0 dB und FINE weit rechts.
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
| [`5_Tests`](5_Tests) | Prüfprogramme für Schaltung, Bestelldaten und Gehäuse, mit [Ergebnis](5_Tests/ergebnis_schaltung.md) |
| [`6_Gehaeuse`](6_Gehaeuse) | 3D-Modell (STEP, STL), [Bohrschablone 1:1](6_Gehaeuse/bohrschablone_1zu1.pdf) und Beschriftung aller Seiten als Vektorgrafik |

## Schaltung und Platine

![Schaltplan](2_Bilder/schaltplan.png)

D5 bis D8 und R14 bis R17 schützen angeschlossene Geräte, falls doch einmal 48 V anliegen und kurzgeschlossen werden. Einzelheiten stehen im [Schutzkonzept](3_Dokumentation/5_Schutzkonzept.md).

![Platine, Vorder- und Rückseite](2_Bilder/platine.png)

Die Platine ist 54 × 64 mm groß, das [Gehäuse](2_Bilder/gehaeuse.png) 60 × 70 × 68 mm.

![3D-Modell, auseinandergezogen](2_Bilder/box_explosion.png)

## Nachbauen

### 1. Platine bei JLCPCB bestellen

JLCPCB bestückt alle Widerstände, Dioden und Kondensatoren und auf Wunsch die vier Schalter.

1. **Poti zuerst kaufen** und auf einen Ausdruck der Platine in Originalgröße legen. Die Platine passt nur zu dieser Poti-Familie.
2. **Schalter vorbestellen:** im JLCPCB-Konto unter „Global Sourcing Parts“ nach `2MD1T2B2M2RES` (Dailywell) suchen. Das dauert etwa 9 bis 20 Tage, Schalter können eine Prüfgebühr von 20 $ kosten, und eine Stornierung ist nicht möglich. Gibt es ihn dort nicht oder ist er zu teuer: selbst kaufen und einlöten.
3. `gerber_v22.zip` hochladen, nicht entpacken.
4. Bestückung wählen, dann `stueckliste_bom_v22.csv` und `bestueckung_cpl_v22.csv` hochladen.
5. SW1, SW3, SW4 und SW5 haben keine JLCPCB-Nummer. Den vorbestellten Schalter zuweisen oder die Zeile abwählen. **Keinen automatisch vorgeschlagenen Ersatz annehmen.**
6. In der Vorschau prüfen: Strich von D1 bis D4 und Plus von C2 bis C5 müssen zur Markierung auf der Platine passen.
7. Zuerst die kleinste Menge bestellen.

### 2. Von Hand löten (pro Box)

| Anzahl | Teil | Typ |
|---|---|---|
| 1 | Poti 5 kΩ **logarithmisch (A)**, ohne Mittelraste | Alpha RD901F-40-15R1-A5K (Tayda): 9 mm, stehend, runde Achse 6,35 mm (1/4 Zoll), 15 mm lang. JLCPCB führt es nicht |
| 4 | Schalter, falls nicht von JLCPCB bestückt | Dailywell 2MD1T2B2M2RES oder baugleich Multicomp Pro 2MD1T2B2M2RE (Farnell 9472991) |
| 1 | Knopf für FINE | für runde 6,35-mm-Achse (1/4 Zoll) mit Madenschraube, höchstens 12 mm Durchmesser |
| 2 | Kombibuchse für INPUT und RETURN | Neutrik NCJ6FI-S |
| 2 | XLR-Buchse für SEND und OUTPUT | Neutrik NC3MD-L-1 |
| 1 | Klinkenbuchse für OUTPUT | Neutrik NMJ6HCD2 |
| 1 | Klinkenbuchse für SEND | Metallgehäuse: mit Kunststoffring, Typ noch offen. Kunststoffgehäuse: NMJ6HCD2 |

Reihenfolge: Elkos prüfen, Schalter, Poti, zuletzt die Kabel zu den Buchsen. Das Poti höchstens 3 Sekunden je Stift bei 350 °C löten. Vor dem Einlöten der Schalter an einem prüfen: Der Hebel zeigt vom geschlossenen Kontakt weg.

**Elkos prüfen, wichtig gegen Brummen:** C2 und C3 sollen gleich sein, der genaue Wert ist egal. Das geht mit einem Kapazitätsmessgerät direkt auf der bestückten Platine, solange keine Kabel angeschlossen sind.

1. C2 und C3 jeweils an den beiden Lötstellen des Elkos messen, danach C4 und C5.
2. Höchstens 4 % Unterschied (bei 22 µF etwa 0,9 µF): nichts tun.
3. Mehr Unterschied: Die Box funktioniert, kann in WET aber etwas mehr brummen. Eine andere Platine nehmen oder einen der beiden Elkos tauschen. Der dunkle Balken auf dem Elko ist Minus.

### 3. In das Gehäuse einbauen

Zum Anpassen zuerst `6_Gehaeuse/gehaeuse.stl` und `deckel.stl` in Kunststoff drucken. Die [Bohrschablone](6_Gehaeuse/bohrschablone_1zu1.pdf) mit 100 % drucken und den Maßstab nachmessen.

1. **Zuerst die Platine** von hinten einsetzen und anschrauben. Sind die Kombibuchsen drin, passt sie nicht mehr hindurch.
2. Danach die Buchsen einsetzen und verdrahten. Die Kabel vorher an der Platine anlöten.
3. Die Stifte der Klinkenbuchsen zeigen zur Front. Die Mitte der Klinkenbuchsen liegt 57,5 mm hinter der Front.

- Abstandshalter: **11 mm lang, rund, höchstens 5 mm Durchmesser**, sonst stößt der bei H4 an C2.
- Am Schraubloch oben links (H1, blanker Ring, hinten mit CHASSIS beschriftet) einen **Abstandshalter aus Metall** verwenden. Er verbindet GND mit dem Metallgehäuse. Die Kontaktstelle am Gehäuse muss blank sein.
- An den drei anderen Löchern **Abstandshalter und Schrauben aus Kunststoff** verwenden oder isolieren.
- Poti FINE: ganz auf die Platine drücken und erst dann löten. Hat es vorne eine kleine Nase neben dem Gewinde, diese abbrechen. Es wird nicht mit der Front verschraubt.
- Knopf FINE: Achse bis zum linken Anschlag drehen, den Strich des Knopfs auf die Markierung bei „−26 dB“ stellen und festschrauben. Rechts muss er dann auf der Markierung bei „−2 dB“ stehen.
- Kabel an der Platine gegen Zug sichern.

### 4. Vor dem ersten Anschließen messen

Mit dem Multimeter, ohne angeschlossene Geräte.

| Messung | Stellung | Soll |
|---|---|---|
| Pin 1 RETURN gegen Pin 1 INPUT | beliebig | 100 Ω |
| Pin 1 SEND gegen Metallgehäuse | beliebig | 100 Ω, nicht 0 Ω |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, DRY | 7,2 kΩ |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, WET | 13,0 kΩ |
| INPUT Pin 2 gegen Pin 3 | INPUT −34 dB | 9,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE rechts | 24,8 kΩ (±1 kΩ) |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE links | 20,3 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE Mitte | etwa 21 kΩ. Bei 22,7 kΩ ist es ein lineares Poti (B5K), also das falsche |

## Platine neu erzeugen

`platine_erzeugen.py` nutzt die Python-Schnittstelle `pcbnew` von KiCad. Die vorliegenden Daten stammen aus KiCad 7.0.11. Das Skript erwartet die Footprints unter `/usr/share/kicad/footprints/` (Linux).

```bash
mkdir -p build && cd build
python3 ../4_Quelldateien/platine_erzeugen.py
```

Es schreibt die KiCad-Platine, `bestueckung_cpl_v22.csv` und den Prüfbericht `drc.rpt` in den aktuellen Ordner. Nach Änderungen an Bauteilen sucht `--suche` neue Leiterbahnen, das dauert mehrere Minuten. `platine_bild.py <platine> <bild.png>` erzeugt das Bild der Platine, `schaltplan_bild.py <bild.svg>` den Schaltplan. Gerber-Dateien müssen danach aus KiCad exportiert werden.

## Am Rechner prüfen

```bash
P=4_Quelldateien/insert_bypass_switcher_v22.kicad_pcb
mkdir -p build
python3 5_Tests/schaltung_testen.py $P build/bericht.md
python3 5_Tests/bestelldaten_testen.py $P 1_JLCPCB_Bestellung
python3 5_Tests/platine_lesen.py $P build/platine.json
python3 5_Tests/gehaeuse_modell.py build/platine.json build/gehaeuse
```

Nötig sind KiCad 7, numpy und ngspice, für das Gehäuse zusätzlich `cadquery`. `beschriftung.py <ordner>` zeichnet die Beschriftung und die Bilder von Front und Gehäuse.

Drehbare 3D-Ansicht mit den Originalmodellen der Hersteller (`ansicht.html` öffnen, sie lädt `modell.js` aus demselben Ordner):

```bash
sh 5_Tests/modelle_laden.sh build/modelle
python3 5_Tests/ansicht_bauen.py build/platine.json 2_Bilder/platine.png build/modelle build/modell.js
cp 5_Tests/ansicht.html build/
```

Die Herstellermodelle gehören Neutrik und liegen deshalb nicht im Repository.

## Offen

- [ ] Bei digitaler Bearbeitung die Verzögerung mit dem eigenen Gerät testen, bevor Platinen bestellt werden
- [ ] Vor dem Bestellen den Lagerbestand von C17917 (R18, R19), C136889 (R1, R2) und C344075 (C2 bis C5) bei JLCPCB prüfen
- [ ] Preis und Verfügbarkeit der Schalter bei „Global Sourcing Parts“ prüfen
- [ ] Am ersten Aufbau nach Gehör prüfen, ob FINE bei COARSE 0 dB zwischen −10 und −20 dB fein genug regelt
- [ ] Platine in Originalgröße ausdrucken und mit echten Teilen vergleichen
- [ ] Klinkenbuchse mit Kunststoffring für SEND aussuchen
- [ ] Einen Kanal bauen und messen
- [ ] Testgehäuse in 3D drucken und alle Teile probeweise einsetzen
- [ ] **Vor der Platine** das Poti kaufen, dabei auf „A5K“ achten und bestätigen lassen, dass es keine Mittelraste hat
- [ ] Einen Schalter mit dem Multimeter prüfen
- [ ] 48 V Phantomspeisung diskutieren und entscheiden, siehe [Überlegungen](3_Dokumentation/5_Schutzkonzept.md#offene-diskussion-48-v-phantomspeisung)
- [ ] Entscheiden, ob der Umschalter DRY / WET einen Schutzbügel bekommt
- [ ] JLCCNC nach mehrfarbigem Druck auf gebogenem Blech fragen
