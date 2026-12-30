# Konzept V22: möglichst wenig Brummen

**Status:** Freigegeben und umgesetzt am 30.12.2026, siehe [Umbauplan](8_Umbauplan_V22.md). Alle Werte sind gerechnet, nichts ist gemessen.

## Ziel

Brummen im WET-Weg so weit senken, wie es passiv und ohne Übertrager sinnvoll geht. Pedale an SEND und RETURN gehören fest dazu.

| Muss | Muss nicht |
|---|---|
| passiv, FINE stufenlos, kein zusätzlicher Schalter | exakt 0 dB im WET-Weg |
| Front, Gehäuse und Bedienung wie V21 | Kondensatormikrofone (48 V), siehe [Schutzkonzept](5_Schutzkonzept.md#48-v-phantomspeisung) |
| Pedale mit Mono-Klinke an RETURN | Pegel für Pedale anheben, die Box verstärkt nicht |

## Lösung

FINE ist ein **einfaches Poti quer zwischen Pin 2 und Pin 3**. Beide Leitungen werden damit immer gleich behandelt, ungleiche Potihälften gibt es nicht mehr.

```mermaid
flowchart LR
    RET[RETURN] --> SW4["SW4 COARSE<br/>0 dB: direkt<br/>−20 dB: 10 kΩ je Leitung"]
    SW4 --> RS["R18, R19<br/>300 Ω je Leitung"] --> RV1["RV1 FINE<br/>10 kΩ log, quer<br/>zwischen Pin 2 und 3"]
    RV1 --> SW1["SW1 WET"] --> C["C2, C3<br/>nachgemessen"] --> OUT[OUTPUT]
```

| Bauteil | V21 | V22 | Warum |
|---|---|---|---|
| RV1 | 2 × 10 kΩ linear | 1 × 10 kΩ logarithmisch | Gleichlauf spielt keine Rolle mehr. 10 kΩ gibt es fertig bestückt, 300 Ω an R18 und R19 gleichen den Regelweg bei COARSE 0 dB aus |
| R1, R2 | 3,3 kΩ | 10 kΩ, 0,1 % | COARSE −20 dB, RETURN sieht dort mindestens 20 kΩ |
| R3, R5 | 220 Ω, 1 kΩ | entfallen | |
| R18, R19 | – | 300 Ω, 1 %, Bauform 1206 | nötig, damit FINE wirken kann. 1206 wegen der Wärme bei lautem Line-Pegel |
| C2 bis C5 | 22 µF ±20 % | 22 µF, höchstens 4 % auseinander | wichtigster Schritt gegen Brummen bei COARSE 0 dB |

## Front

Wie V21, nur die Enden von FINE heißen −37 dB und −3 dB.

<img src="../2_Bilder/front.png" width="420" alt="Front V22">

## Pegel

Mikrofoneingang (3 kΩ) an OUTPUT, Kennlinie und 10 Ω Restwiderstand laut CTR-Datenblatt. Ist der Restwiderstand kleiner, wird es ganz links leiser.

| Drehweg FINE | 0 % | 5 % | 10 % | 25 % | 50 % | 75 % | 100 % |
|---|---|---|---|---|---|---|---|
| COARSE 0 dB | −37,7 | −37,7 | −20,7 | −10,3 | −5,0 | −3,1 | −2,6 |
| COARSE −20 dB | −66,4 | −66,4 | −48,8 | −36,0 | −27,0 | −22,0 | −20,4 |

- **Line-Gerät an Mikrofoneingang** (etwa −34 bis −40 dB nötig): COARSE −20 dB, FINE bei etwa 21 bis 28 %. Höchstens 2,5 dB je 2° Drehung, also mit ruhiger Hand einstellbar.
- **Schwachstelle:** Werte zwischen −10 und −20 dB liegen bei COARSE 0 dB auf etwa 11 bis 26 % des Drehwegs. Noch leisere Werte sind nur grob einstellbar. V21 ist hier besser.
- An einem Line-Eingang mit 10 kΩ liefert COARSE −20 dB ganz rechts etwa −15 dB.
- WET ist ganz rechts etwa 1,5 dB leiser als DRY (−1,1 dB). Ausgleich am Ausgangsregler des Geräts an RETURN.

## Brummen

Rest am OUTPUT bei WET, 1 mV Störung zwischen den Massen, in 95 % der Fälle weniger, jeweils ungünstigste Stellung:

| | COARSE 0 dB | COARSE −20 dB |
|---|---|---|
| V21 wie geliefert | ca. 70 µV | ca. 30 µV |
| V21, Potihälften und Elkos auf 2 % ausgesucht | ca. 7 µV | ca. 3 µV |
| **V22, symmetrisches Gerät an RETURN** | **ca. 3 µV** | **ca. 0,4 µV** |
| **V22, Pedal mit 1 kΩ und Mono-Klinke** | ca. 280 µV | **ca. 8 µV** |

Bei einem Gerät ohne Schutzleiter ist die Störung etwa 16-mal so groß. Kabel, Abschirmung und die Eingänge der anderen Geräte sind nicht mitgerechnet und können überwiegen.

## Pedale

**An RETURN:** COARSE immer auf −20 dB. Bei COARSE 0 dB und FINE ganz links sieht das Pedal nur etwa 600 Ω und verliert Bass und Pegel.

**An SEND:** Hier liegt die größte Brummquelle, und V21 hat sie genauso. Eine Mono-Klinke verbindet Pin 3 mit der Masse von SEND. Dadurch wird auch DRY unsymmetrisch:

| Stecker in SEND (SEND ON) | Brummen in DRY je 1 mV Störung | Pegel am Pedal |
|---|---|---|
| Mono-Klinke, Quelle erdfrei (Mikrofon) | ca. 95 µV | −1 dB |
| Mono-Klinke, Quelle geerdet (Line) | ca. 415 µV, je nach Quelle bis etwa 800 µV, DRY wird außerdem leiser | etwa −3 dB |
| **Stereoklinke, Ring nicht angeschlossen** | **unter 1 µV** | etwa −7 dB |

Der offene Ring schützt nur DRY. Am Eingang des Pedals bleibt die volle Störung, weil er unsymmetrisch ist. Regeln für die Anleitung:

1. Pedal mit **Batterie oder isoliertem Netzteil** betreiben. Ohne Masseschleife gibt es keine Störung, das ist die wirksamste Maßnahme.
2. Für SEND ein Kabel mit **Stereoklinke an der Box und offenem Ring** verwenden.
3. Mikrofone sind für Pedale zu leise und rauschen dann. Zwischen SEND und Pedal gehört ein Vorverstärker oder Interface.

## Betrachtete Wege

| Weg | Entscheidung |
|---|---|
| **Querpoti ohne Zusatzschalter** | **gewählt:** wenig Brummen, Bedienung wie V21 |
| Querpoti mit Schalter FINE ON / OFF | bringt nur etwa 1,5 dB mehr Pegel, kostet Platz und einen dreipoligen Schalter |
| V21 behalten, Poti und Elkos aussuchen | keine neue Platine, Regelweg besser, aber etwa das Zwei- bis Dreifache an Restbrummen bei COARSE 0 dB und das Sieben- bis Achtfache bei −20 dB |
| Übertrager | am wirksamsten, extern jederzeit nachrüstbar |

## Beim Umsetzen entschieden

- **Poti:** CTR R09542N0-FB12.5A7.0-A103-005 (C18213420), am 30.12.2026 bei JLCPCB 105 auf Lager und dort bestückbar. Zuerst war das Alpha RD901F mit 5 kΩ geplant, das Lochbild ist gleich.
- **Kein zusätzlicher 3-Ω-Widerstand:** Das Poti hat selbst bis zu 10 Ω Restwiderstand.
- **Elkos:** gepolt, von JLCPCB bestückt und danach auf der Platine nachgemessen. Ungeprüft (±20 %) wären es bis ca. 23 µV bei COARSE 0 dB und ca. 4 µV bei −20 dB. Bipolare mit 22 µF und 63 V fanden sich nicht, siehe [Schutzkonzept](5_Schutzkonzept.md#b-bipolare-elkos).
- **Regelweg:** statt auf dem Steckbrett mit den Grenzkurven des Datenblatts (10 bis 25 % bei halber Drehung) gerechnet: höchstens 2,5 dB je 2° Drehung.
- **Schutz:** 48-V-Spitzen wie bei V21, siehe [Schutzkonzept](5_Schutzkonzept.md).
