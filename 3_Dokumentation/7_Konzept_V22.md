# Konzept V22: möglichst wenig Brummen

**Status:** Freigegeben am 30.12.2026, noch nicht umgesetzt, siehe [Umbauplan](8_Umbauplan_V22.md). Platine, Gehäuse und Bestelldaten sind weiterhin V21. Alle Werte sind gerechnet, nichts ist gemessen.

## Ziel

Brummen im WET-Weg so weit senken, wie es passiv und ohne Übertrager sinnvoll geht. Pedale an SEND und RETURN gehören fest dazu.

| Muss | Muss nicht |
|---|---|
| passiv, FINE stufenlos, kein zusätzlicher Schalter | exakt 0 dB im WET-Weg |
| Front, Gehäuse und Bedienung wie V21 | Kondensatormikrofone (48 V), siehe [Schutzkonzept](5_Schutzkonzept.md#offene-diskussion-48-v-phantomspeisung) |
| Pedale mit Mono-Klinke an RETURN | Pegel für Pedale anheben, die Box verstärkt nicht |

## Lösung

FINE ist ein **einfaches Poti quer zwischen Pin 2 und Pin 3**. Beide Leitungen werden damit immer gleich behandelt, ungleiche Potihälften gibt es nicht mehr.

```mermaid
flowchart LR
    RET[RETURN] --> SW4["SW4 COARSE<br/>0 dB: direkt<br/>−20 dB: 10 kΩ je Leitung"]
    SW4 --> RS["150 Ω je Leitung"] --> RV1["RV1 FINE<br/>5 kΩ log, quer<br/>zwischen Pin 2 und 3"]
    RV1 --> C["C2, C3<br/>gepaart"] --> SW1["SW1 WET"] --> OUT[OUTPUT]
```

| Bauteil | V21 | V22 | Warum |
|---|---|---|---|
| RV1 | 2 × 10 kΩ linear | 1 × 5 kΩ logarithmisch | Gleichlauf spielt keine Rolle mehr. 5 kΩ verteilt den Regelweg besser als 10 kΩ |
| R1, R2 | 3,3 kΩ | 10 kΩ, möglichst 0,1 % | COARSE −20 dB, RETURN sieht dort mindestens 20 kΩ |
| R3, R5 | 220 Ω, 1 kΩ | entfallen | |
| neu, 2 Stück | – | 150 Ω, möglichst 0,1 %, Bauform 1206 | nötig, damit FINE wirken kann. 1206 wegen der Wärme bei lautem Line-Pegel |
| neu | – | 3 Ω in Reihe mit RV1 | begrenzt FINE ganz links auf etwa −44 dB |
| C2 bis C5 | 22 µF ±20 % | 22 µF, paarweise auf 2 % gleich | wichtigster Schritt gegen Brummen bei COARSE 0 dB |

## Front

Wie V21, nur das rechte Ende von FINE heißt −2 dB statt 0 dB.

<img src="../2_Bilder/front_v22_entwurf.png" width="420" alt="Front V22, Entwurf">

## Pegel

Mikrofoneingang (3 kΩ) an OUTPUT. Der genaue Verlauf hängt vom Poti ab.

| Drehweg FINE | 0 % | 5 % | 10 % | 25 % | 50 % | 75 % | 100 % |
|---|---|---|---|---|---|---|---|
| COARSE 0 dB | −44 | −17 | −12 | −7,5 | −5 | −2,4 | **−2,0 dB** |
| COARSE −20 dB | −77 | −49 | −43 | −36 | −31 | −24 | **−22 dB** |

- **Line-Gerät an Mikrofoneingang** (etwa −34 bis −40 dB nötig): COARSE −20 dB, FINE bei etwa 15 bis 35 %. Gut einstellbar.
- **Schwachstelle:** Werte zwischen etwa −10 und −20 dB liegen bei COARSE 0 dB auf den ersten 15 % des Drehwegs und sind nur grob einstellbar. V21 ist hier besser.
- An einem Line-Eingang mit 10 kΩ liefert COARSE −20 dB ganz rechts etwa −18 dB.
- WET ist ganz rechts etwa 1 dB leiser als DRY (−1,1 dB). Ausgleich am Ausgangsregler des Geräts an RETURN.

## Brummen

Rest am OUTPUT bei WET, 1 mV Störung zwischen den Massen, in 95 % der Fälle weniger, jeweils ungünstigste Stellung:

| | COARSE 0 dB | COARSE −20 dB |
|---|---|---|
| V21 wie geliefert | ca. 70 µV | ca. 30 µV |
| V21, Potihälften und Elkos auf 2 % ausgesucht | ca. 7 µV | ca. 3 µV |
| **V22, symmetrisches Gerät an RETURN** | **ca. 2,5 µV** | **ca. 0,3 µV** |
| **V22, Pedal mit 1 kΩ und Mono-Klinke** | ca. 300 µV | **ca. 6,5 µV** |

Bei einem Gerät ohne Schutzleiter ist die Störung etwa 16-mal so groß. Kabel, Abschirmung und die Eingänge der anderen Geräte sind nicht mitgerechnet und können überwiegen.

## Pedale

**An RETURN:** COARSE immer auf −20 dB. Bei COARSE 0 dB und FINE ganz links sieht das Pedal nur etwa 300 Ω und verliert Bass und Pegel.

**An SEND:** Hier liegt die größte Brummquelle, und V21 hat sie genauso. Eine Mono-Klinke verbindet Pin 3 mit der Masse von SEND. Dadurch wird auch DRY unsymmetrisch:

| Stecker in SEND (SEND ON) | Brummen in DRY je 1 mV Störung | Pegel am Pedal |
|---|---|---|
| Mono-Klinke, Quelle erdfrei (Mikrofon) | ca. 95 µV | −1 dB |
| Mono-Klinke, Quelle geerdet (Line) | ca. 415 µV, DRY wird außerdem leiser | etwa −3 dB |
| **Stereoklinke, Ring nicht angeschlossen** | **unter 1 µV** | etwa −7 dB |

Der offene Ring schützt nur DRY. Am Eingang des Pedals bleibt die volle Störung, weil er unsymmetrisch ist. Regeln für die Anleitung:

1. Pedal mit **Batterie oder isoliertem Netzteil** betreiben. Ohne Masseschleife gibt es keine Störung, das ist die wirksamste Maßnahme.
2. Für SEND ein Kabel mit **Stereoklinke an der Box und offenem Ring** verwenden.
3. Mikrofone sind für Pedale zu leise und rauschen dann. Vor INPUT gehört ein Vorverstärker.

## Betrachtete Wege

| Weg | Entscheidung |
|---|---|
| **Querpoti ohne Zusatzschalter** | **gewählt:** wenig Brummen, Bedienung wie V21 |
| Querpoti mit Schalter FINE ON / OFF | bringt nur etwa 1,5 dB mehr Pegel, kostet Platz und einen dreipoligen Schalter |
| V21 behalten, Poti und Elkos aussuchen | keine neue Platine, Regelweg besser, aber etwa das Dreifache an Restbrummen bei COARSE 0 dB und das Zehnfache bei −20 dB |
| Übertrager | am wirksamsten, extern jederzeit nachrüstbar |

## Offen vor dem Zeichnen

- [ ] **Poti beschaffen:** 5 kΩ logarithmisch in 9-mm-Bauform ist seltener als 10 kΩ. Gefunden wurde bisher nur ein Typ mit anderer Achse, nicht auf Lager. Mit 10 kΩ ginge es auch: ganz rechts −1,7 dB, dafür drängt sich der Regelweg noch stärker links.
- [ ] **Elkos:** gepolt und gepaart, oder gleich bipolar. Bipolare mit 22 µF und 63 V gibt es bedrahtet, etwa 9 bis 10 mm Durchmesser. Platz auf der Platine prüfen.
- [ ] **Schutz bei 48 V und Endstufen** mit den neuen Widerständen neu rechnen.
- [ ] **Regelweg testen:** Querpoti mit 150 Ω auf einem Steckbrett aufbauen und nach Gehör beurteilen, bevor die Platine gezeichnet wird.
