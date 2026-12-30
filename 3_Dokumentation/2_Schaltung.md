# Schaltung

Der Ton läuft durchgehend symmetrisch auf Pin 2 und Pin 3. Verstärkt wird nur in den angeschlossenen Geräten.

## Signalweg

```mermaid
flowchart LR
    IN[INPUT] --> SW5["SW5 INPUT<br/>0 dB / −34 dB"]
    SW5 --> SW3["SW3 SEND<br/>ON / OFF"] --> SEND[SEND] --> FX[Externe Bearbeitung]
    SW5 -->|DRY| SW1["SW1<br/>DRY / WET"]
    FX --> RET[RETURN] --> SW4["SW4 COARSE<br/>0 dB / −20 dB"] --> RV1["RV1 FINE<br/>−3 bis −37 dB"]
    RV1 -->|WET| SW1 --> OUT[OUTPUT]
```

Auf der Front zeigen farbige Linien denselben Weg: grün von INPUT zu SEND, orange DRY, blau WET, weiß zum OUTPUT.

## Schaltplan

![Schaltplan](../4_Bilder/schaltplan.png)

Gezeichnet sind SW5 auf 0 dB, SEND ON, SW1 auf DRY und SW4 auf −20 dB. Leitungen, die sich ohne Punkt kreuzen, sind nicht verbunden. Der Aufdruck der Platine nennt SW1 „OUTPUT SOURCE“ mit INPUT (= DRY) und RETURN (= WET).

## Anschlüsse

| Anschluss | Buchse | Pin 1 | Pin 2 | Pin 3 |
|---|---|---|---|---|
| INPUT | Kombi XLR/Klinke, oben | GND | Ton + | Ton − |
| RETURN | Kombi XLR/Klinke, oben | LOOP_GND | Ton + | Ton − |
| SEND | XLR male und Klinke, unten | LOOP_GND | Ton + | Ton − |
| OUTPUT | XLR male und Klinke, unten | GND | Ton + | Ton − |

- **Kombibuchsen:** XLR und Klinke werden parallel verdrahtet: Pin 1 mit Schaft, Pin 2 mit Spitze, Pin 3 mit Ring.
- **Klinke an SEND und OUTPUT:** liegt parallel zur XLR-Buchse und führt dasselbe Signal. Die Kabel gehen von Buchse zu Buchse. Kontakte S, T und R verwenden, TN, RN und SN bleiben frei, siehe [Einbau](7_Nachbauen.md#3-in-das-gehäuse-einbauen).
- **SEND-Klinke:** Ihr Schaft liegt auf LOOP_GND und darf ein Metallgehäuse nicht berühren. Deshalb wird die Neutrik NMJ6HFD2 verwendet: Gewinde, Scheibe und Mutter sind aus Kunststoff. Ein Metallring wie bei der NMJ6HCD2 kann Kontakt zum Schaft haben und den Ground Loop Breaker überbrücken, dann kann es brummen. OUTPUT bekommt denselben Typ, damit man nichts vertauschen kann. Nötig ist es dort nicht, weil GND ohnehin am Gehäuse liegt.
- **Nur Stereo-Klinkenkabel (TRS)** an SEND und OUTPUT. Ein Mono-Stecker legt Pin 3 auf Masse, auch an der XLR-Buchse daneben, und kann sogar DRY brummen lassen. Für Pedale siehe [Geräte](3_Geraete.md#pedale).

## Bauteile

| Teil | Wert | Aufgabe | Warum so gewählt |
|---|---|---|---|
| SW1 | zweipoliger Umschalter (DPDT ON-ON), Gold (Nidec ATE2D-2M3-10-Z) | wählt DRY oder WET für OUTPUT | zweipolig, damit Pin 2 und 3 gemeinsam schalten. Gold, weil Silberkontakte bei schwachen Mikrofonsignalen mit der Zeit knacken können |
| SW3 | wie SW1 | SEND an oder auf Masse | Masse statt offen, damit der Eingang der Bearbeitung ruhig bleibt |
| SW4 | wie SW1 | COARSE: 0 dB oder −20 dB | bei 0 dB liegt nur der Schalter im Weg |
| SW5 | wie SW1 | INPUT: 0 dB oder −34 dB | sitzt vor der Aufteilung, damit SEND und OUTPUT denselben Pegel bekommen |
| RV1 | 10 kΩ logarithmisch (CTR R09542N0-FB12.5A7.0-A103-005) | FINE: stellt RETURN stufenlos ein | liegt quer zwischen Pin 2 und 3, dadurch bleiben beide Leitungen gleich, siehe [FINE und Brummen](#fine-und-brummen). Der Schleifer ist mit dem rechten Ende verbunden: Verliert er kurz Kontakt, wird es lauter, aber keine Leitung ist offen |
| R18, R19 | 300 Ω, 1 % | Vorwiderstände für FINE | ohne sie könnte FINE nichts absenken. Größer hieße mehr Verlust ganz rechts, kleiner mehr Last für das Gerät an RETURN, siehe [Vergleich](6_Alternativen.md#fine-wie-der-pegel-eingestellt-wird). Bauform 1206 wegen der Wärme bei lautem Line-Pegel |
| R1, R2 | 10 kΩ, 0,1 % | dämpfen RETURN bei COARSE −20 dB | RETURN sieht dort mindestens 20 kΩ, das vertragen auch Pedale |
| R7, R8 | 4,7 kΩ, 1 % | dämpfen INPUT bei −34 dB | belasten Line-Geräte nur mit etwa 10 kΩ |
| R9 | 220 Ω, 1 % | bildet mit R7 und R8 den Spannungsteiler | macht aus Line etwa Mikrofonpegel und verhält sich am Ausgang ähnlich wie ein Mikrofon |
| C2, C3 | 22 µF, 63 V, Elko, **höchstens 4 % auseinander** | halten 48 V vom Gerät an OUTPUT ab | 63 V, weil Phantomspeisung 48 V hat. 22 µF, damit Bässe durchgehen. Gleiche Werte helfen gegen Brummen |
| C4, C5 | 22 µF, 63 V, Elko | halten 48 V vom Gerät an SEND ab | wie C2 und C3 |
| R10, R11 | 22 kΩ, 1 % | halten den Ausgangszweig auf 0 V | leiten den Leckstrom der Elkos ab, damit das Umschalten leise bleibt |
| R12, R13 | 22 kΩ, 1 % | halten den INPUT-Zweig auf 0 V | wie R10 und R11 |
| R14 bis R17 | 10 Ω, stoßfest (Panasonic ERJ-P08) | begrenzen den Strom, wenn sich C2 bis C5 entladen | siehe [Schutzkonzept](5_Schutzkonzept.md) |
| D5 bis D8 | SMF15CA | begrenzen die Spannung an den Geräten | siehe [Schutzkonzept](5_Schutzkonzept.md) |
| R4 | 100 Ω, 1 % | verbindet LOOP_GND mit GND | groß genug gegen die Masseschleife, klein genug für einen gemeinsamen Bezug |
| C1 | 10 nF, 50 V | verbindet den Schirm für Funkfrequenzen | bei 1 MHz etwa 16 Ω, bei 50 Hz etwa 320 kΩ, also ohne Wirkung auf Brummen |
| D1 bis D4 | S3MA (3 A, 1000 V) | begrenzen die Spannung zwischen den Massen auf etwa 1,2 V, bei 3 A auf höchstens 2,2 V | zwei in Reihe pro Richtung, damit sie im Normalbetrieb nicht leiten |
| JP1 | Lötbrücke, offen | verbindet die Massen direkt | Reserve, falls der Ground Loop Breaker in einem Aufbau nicht hilft |

## Pegel

Gerechnet mit 150 Ω Quellwiderstand, Mikrofoneingängen mit 3 kΩ und der Kennlinie des Potis laut Datenblatt. Alle Stellungen stehen im [Testbericht](../5_Tests/Ergebnisse/ergebnis_schaltung.md).

### RETURN LEVEL: COARSE und FINE

| COARSE | FINE links | FINE Viertel | FINE Mitte | FINE rechts | Für |
|---|---|---|---|---|---|
| 0 dB | −37 dB oder leiser | −10 dB | −5 dB | −2,6 dB | Geräte mit Mikrofonpegel, Line durchleiten |
| −20 dB | −66 dB oder leiser | −36 dB | −27 dB | −20,4 dB | Pedale und Line-Geräte, OUTPUT an einem Mikrofoneingang |

An einem Line-Eingang mit 10 kΩ sind es ganz rechts etwa −1,3 dB und −15 dB.

Der ganze Regelweg in dB:

| Drehweg FINE | 0 % | 5 % | 10 % | 25 % | 50 % | 75 % | 100 % |
|---|---|---|---|---|---|---|---|
| COARSE 0 dB | −37,7 | −37,7 | −20,7 | −10,3 | −5,0 | −3,1 | −2,6 |
| COARSE −20 dB | −66,4 | −66,4 | −48,8 | −36,0 | −27,0 | −22,0 | −20,4 |

Ein Line-Gerät an einem Mikrofoneingang braucht etwa −34 bis −40 dB. Das liegt bei COARSE −20 dB auf etwa 21 bis 28 % des Drehwegs. Schwachstelle: Bei COARSE 0 dB liegen −10 bis −20 dB auf nur etwa 11 bis 26 % des Drehwegs, noch leisere Werte sind nur grob einstellbar. Das ist der Preis für das geringe Brummen.

RETURN LEVEL hat nur eine Aufgabe: RETURN so laut machen wie INPUT.

1. Bei Pedalen und Line-Geräten mit COARSE −20 dB und FINE ganz links beginnen.
2. FINE nach rechts drehen, bis WET so laut ist wie DRY.
3. Reicht es ganz rechts nicht, FINE wieder nach links drehen, COARSE auf 0 dB stellen und neu angleichen.

FINE hat keine Rasten. In der rechten Hälfte ändert sich der Pegel am feinsten, ganz links am gröbsten: im nutzbaren Bereich höchstens etwa 1,8 dB (COARSE 0 dB) und 2,5 dB (COARSE −20 dB) je 2° Drehung, auch mit der ungünstigsten Kennlinie laut Datenblatt. Bei COARSE −20 dB und sehr leisen Pegeln um −50 dB wird es grob, dann das Gerät an RETURN leiser stellen. Die ersten und letzten etwa 5 % des Drehwegs ändern nichts. Muss RETURN bei COARSE 0 dB um mehr als etwa 15 dB leiser werden, besser am Ausgangsregler des Geräts absenken.

**Last (Impedanz) an RETURN:** Sie sagt, wie viel Strom das angeschlossene Gerät liefern muss. Weniger Ohm heißt mehr Arbeit für das Gerät. Wird es zu viel, wird der Ton leiser, dünner oder verzerrt. FINE nach links **senkt** die Impedanz, COARSE −20 dB hebt sie stark an.

| COARSE | FINE | Impedanz (gerechnet) |
|---|---|---|
| 0 dB | −10 dB | etwa 950 Ω |
| 0 dB | −20 dB | etwa 680 Ω |
| 0 dB | ganz links | 600 Ω, tiefer geht es nicht |
| −20 dB | beliebig | über 20 kΩ |

- **Line-Geräte und Interfaces**, die für 600 Ω ausgelegt sind, lassen sich mit FINE über den ganzen Weg regeln, auch bei COARSE 0 dB. Braucht ein Gerät laut Datenblatt mehr, COARSE −20 dB nehmen.
- **Pedale** immer mit COARSE −20 dB betreiben, **Cinch-Ausgänge und Röhrengeräte** auch, wenn OUTPUT an einem Mikrofoneingang hängt. Am Line-Eingang gehören Cinch und Röhre auf COARSE 0 dB und FINE ganz rechts. Ihr Innenwiderstand liegt oft bei 1 kΩ und mehr. An 600 Ω gehen dann über 8 dB und der Bass verloren.

**Höchster Pegel:** Bei COARSE 0 dB und FINE in der linken Hälfte nicht dauerhaft lauter als +4 dBu (üblicher Profi-Line-Pegel). Weit links fließt der Strom nur durch einen kleinen Teil der Widerstandsbahn, sie kann sonst verschleißen. Kurze Spitzen und COARSE −20 dB sind unkritisch.

### INPUT

SW5 liegt vor der Aufteilung auf SEND und SW1. Die Geräte an SEND und OUTPUT bekommen dadurch denselben Pegel.

| Stellung | Dämpfung | Beispiel | Wann |
|---|---|---|---|
| 0 dB | höchstens ca. 1 dB | 3 mV bleiben ca. 3 mV | Mikrofon → Mikrofoneingang, Line → Line-Eingang |
| −34 dB, LINE → MIC | ca. 34 dB | aus 0,3 V werden ca. 6 mV | Line-Gerät an INPUT, aber Mikrofoneingänge an OUTPUT und SEND |

Fein eingestellt wird mit GAIN an den angeschlossenen Geräten. Danach RETURN mit RETURN LEVEL an INPUT angleichen.

### FINE und Brummen

Das Gerät an OUTPUT bildet die Differenz aus Pin 2 und Pin 3. Brummen, das beide Leitungen gleich trifft, hebt sich dabei auf. Dafür müssen beide Leitungen gleich behandelt werden. FINE liegt deshalb quer zwischen den Leitungen und wirkt auf beide immer gleich.

Rest am OUTPUT bei WET für 1 mV Störung zwischen den Massen, in 95 % der Fälle weniger, ungünstigste Stellung von FINE:

| | COARSE 0 dB | COARSE −20 dB |
|---|---|---|
| **C2 und C3 höchstens 4 % auseinander** | **ca. 3 µV** | **ca. 0,4 µV** |
| Elkos ungeprüft (±20 %) | ca. 23 µV | ca. 4 µV |
| Pedal mit 1 kΩ und Mono-Klinke | ca. 280 µV | ca. 8 µV |

Der Rest kommt fast nur von C2 und C3: Bei 50 Hz wirkt jeder wie etwa 145 Ω, bei ±20 % Toleranz aber zwischen 121 und 181 Ω. Deshalb werden sie auf der fertigen Platine nachgemessen, siehe [Anleitung](7_Nachbauen.md#2-elkos-prüfen). Bei einem Gerät ohne Schutzleiter ist die Störung etwa 16-mal so groß. Kabel, Abschirmung und die Eingänge der anderen Geräte sind nicht mitgerechnet und können überwiegen.

## Masse: Ground Loop Breaker

**Das Problem:** Zwei Geräte mit Netzstecker sind schon über den Schutzleiter miteinander verbunden. Verbindet man zusätzlich ihre Audiokabel, entsteht ein geschlossener Kreis, die Masseschleife. Darin fließt ein kleiner 50-Hz-Strom über die Kabelschirme, und der ist als Brummen zu hören.

**Die Lösung:** Die Box hat zwei getrennte Massen. INPUT, OUTPUT und das Gehäuse liegen auf GND, SEND und RETURN auf LOOP_GND. Verbunden sind sie nur über drei Wege, die parallel liegen:

- **R4 (100 Ω)** bremst den Brummstrom, hält beide Seiten aber auf fast gleichem Potenzial.
- **C1 (10 nF)** verbindet die Schirme für Funkfrequenzen, bei 50 Hz wirkt er praktisch nicht.
- **D1 bis D4** leiten erst ab etwa 1,2 V und begrenzen die Spannung bei einem Fehler.

Einen Schalter (Ground Lift) braucht es dafür nicht. Wird Pin 1 von SEND oder RETURN mit dem Metallgehäuse verbunden, ist der Ground Loop Breaker überbrückt und wirkungslos.

| Fall | Wirksames Bauteil | Ergebnis |
|---|---|---|
| Masseschleife, ca. 1 mV | R4 | Strom sinkt von 10 mA auf ca. 0,01 mA |
| Bearbeitungsgerät ohne Schutzleiter, ca. 0,16 mA | R4 | ca. 16 mV zwischen den Massen |
| Funk ab etwa 1 MHz | C1 | nur noch ca. 16 Ω zwischen den Massen |
| Spannung über etwa 1,2 V | D1 bis D4 | Dioden leiten und schützen R4 |

Bei vier Boxen liegen die Verbindungen parallel, aus 100 Ω werden zusammen 25 Ω. Das bremst die Masseschleife weiterhin auf etwa ein 250stel.
