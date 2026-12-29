# Schaltung

Der Ton läuft durchgehend symmetrisch auf Pin 2 und Pin 3. Verstärkt wird nur in den angeschlossenen Geräten.

## Signalweg

```mermaid
flowchart LR
    IN[INPUT] --> SW5["SW5 INPUT<br/>0 dB / −34 dB"]
    SW5 --> SW3["SW3 SEND<br/>ON / OFF"] --> SEND[SEND] --> FX[Externe Bearbeitung]
    SW5 -->|DRY| SW1["SW1<br/>DRY / WET"]
    FX --> RET[RETURN] --> SW4["SW4 COARSE<br/>0 dB / −20 dB"] --> RV1["RV1 FINE<br/>0 bis −40 dB"]
    RV1 -->|WET| SW1 --> OUT[OUTPUT]
```

Auf der Front zeigen farbige Linien denselben Weg: grün von INPUT zu SEND, orange DRY, blau WET, weiß zum OUTPUT.

## Schaltplan

![Schaltplan](../2_Bilder/schaltplan.png)

Gezeichnet sind SW5 auf 0 dB, SEND ON, SW1 auf INPUT (DRY) und SW4 auf −20 dB. Leitungen, die sich ohne Punkt kreuzen, sind nicht verbunden. Platine und Schaltplan nennen den Umschalter SW1 „OUTPUT SOURCE“ mit INPUT und RETURN, das Gehäuse DRY und WET.

## Anschlüsse

| Anschluss | Buchse | Pin 1 | Pin 2 | Pin 3 |
|---|---|---|---|---|
| INPUT | Kombi XLR/Klinke, oben | GND | Ton + | Ton − |
| RETURN | Kombi XLR/Klinke, oben | LOOP_GND | Ton + | Ton − |
| SEND | XLR male und Klinke, unten | LOOP_GND | Ton + | Ton − |
| OUTPUT | XLR male und Klinke, unten | GND | Ton + | Ton − |

- **Kombibuchsen:** XLR und Klinke werden parallel verdrahtet: Pin 1 mit Schaft, Pin 2 mit Spitze, Pin 3 mit Ring.
- **Klinke an SEND und OUTPUT:** liegt parallel zur XLR-Buchse und führt dasselbe Signal. Die Kabel gehen von Buchse zu Buchse.
- **SEND-Klinke:** Ihr Schaft liegt auf LOOP_GND und darf ein Metallgehäuse nicht berühren. Die NMJ6HCD2 hat vorne einen Metallring, der Kontakt zum Schaft haben kann. Im Metallgehäuse braucht SEND deshalb eine Buchse mit Kunststoffring.
- **Nur Stereo-Klinkenkabel (TRS)** an SEND und OUTPUT. Ein Mono-Stecker legt Pin 3 auf Masse, auch an der XLR-Buchse daneben.

## Bauteile

| Teil | Wert | Aufgabe | Warum so gewählt |
|---|---|---|---|
| SW1 | DPDT ON-ON, Gold (Multicomp Pro 2MD1T2B2M2RE) | wählt DRY oder WET für OUTPUT | zweipolig, damit Pin 2 und 3 gemeinsam schalten. Gold, weil Silberkontakte bei schwachen Mikrofonsignalen mit der Zeit knacken können |
| SW3 | wie SW1 | SEND an oder auf Masse | Masse statt offen, damit der Eingang der Bearbeitung ruhig bleibt |
| SW4 | wie SW1 | COARSE: 0 dB oder −20 dB | bei 0 dB liegt nur der Schalter im Weg |
| SW5 | wie SW1 | INPUT: 0 dB oder −34 dB | sitzt vor der Aufteilung, damit SEND und OUTPUT denselben Pegel bekommen |
| RV1 | 2 × 10 kΩ linear, Doppelpoti (Alpha RD902F-40-15F-B10K) | FINE: stellt RETURN stufenlos ein | je ein Regler pro Leitung. Ganz rechts ist der Ausgang direkt mit dem Eingang verbunden, deshalb echte 0 dB |
| R1, R2 | 3,3 kΩ, 1 % | dämpfen RETURN bei COARSE −20 dB | ergeben mit R5 rund −20 dB |
| R5 | 1 kΩ, 1 % | bildet mit R1 und R2 den Spannungsteiler | |
| R3 | 220 Ω, 1 % | verbindet die linken Enden von RV1 | legt das linke Ende von FINE auf −40 dB fest |
| R7, R8 | 4,7 kΩ, 1 % | dämpfen INPUT bei −34 dB | belasten Line-Geräte nur mit etwa 10 kΩ |
| R9 | 220 Ω, 1 % | bildet mit R7 und R8 den Spannungsteiler | macht aus Line etwa Mikrofonpegel und verhält sich am Ausgang ähnlich wie ein Mikrofon |
| C2, C3 | 22 µF, 63 V, Elko | halten 48 V vom Gerät an OUTPUT ab | 63 V, weil Phantomspeisung 48 V hat. 22 µF, damit Bässe durchgehen |
| C4, C5 | 22 µF, 63 V, Elko | halten 48 V vom Gerät an SEND ab | wie C2 und C3 |
| R10, R11 | 22 kΩ, 1 % | halten den Ausgangszweig auf 0 V | leiten den Leckstrom der Elkos ab, damit das Umschalten leise bleibt |
| R12, R13 | 22 kΩ, 1 % | halten den INPUT-Zweig auf 0 V | wie R10 und R11 |
| R14 bis R17 | 10 Ω, stoßfest (Panasonic ERJ-P08) | begrenzen den Strom, wenn sich C2 bis C5 entladen | siehe [Schutzkonzept](5_Schutzkonzept.md) |
| D5 bis D8 | SMF15CA | begrenzen die Spannung an den Geräten | siehe [Schutzkonzept](5_Schutzkonzept.md) |
| R4 | 100 Ω, 1 % | verbindet LOOP_GND mit GND | groß genug gegen die Masseschleife, klein genug für einen gemeinsamen Bezug |
| C1 | 10 nF, 50 V | verbindet den Schirm für Funkfrequenzen | bei 1 MHz etwa 16 Ω, bei 50 Hz etwa 320 kΩ, also ohne Wirkung auf Brummen |
| D1 bis D4 | S3MA (3 A, 1000 V) | begrenzen die Spannung zwischen den Massen auf etwa 1,2 V | zwei in Reihe pro Richtung, damit sie im Normalbetrieb nicht leiten |
| JP1 | Lötbrücke, offen | verbindet die Massen direkt | Reserve, falls der Ground Loop Breaker in einem Aufbau nicht hilft |

## Pegel

Gerechnet mit 150 Ω Quellwiderstand und Mikrofoneingängen mit 3 kΩ. Alle Stellungen stehen im [Testbericht](../5_Tests/ergebnis_schaltung.md).

### RETURN LEVEL: COARSE und FINE

| COARSE | FINE links | FINE Mitte | FINE rechts | Für |
|---|---|---|---|---|
| 0 dB | −40 dB | −15 dB | −0,7 dB | alles bis etwa −15 dB, Geräte mit Mikrofonpegel, Line durchleiten |
| −20 dB | −58 dB | −33 dB | −20,5 dB | Bearbeitung mit Line-Ausgang, OUTPUT an einem Mikrofoneingang |

RETURN LEVEL hat nur eine Aufgabe: RETURN so laut machen wie INPUT.

1. Bei Line-Geräten mit COARSE −20 dB und FINE ganz links beginnen.
2. FINE nach rechts drehen, bis WET so laut ist wie DRY.
3. Reicht es ganz rechts nicht, FINE wieder nach links drehen, COARSE auf 0 dB stellen und neu angleichen.

FINE hat keine Rasten. In der rechten Hälfte ändert sich der Pegel am feinsten, ganz links am gröbsten. Die Skala gilt immer zusätzlich zu COARSE.

### INPUT

SW5 liegt vor der Aufteilung auf SEND und SW1. Die Geräte an SEND und OUTPUT bekommen dadurch denselben Pegel.

| Stellung | Dämpfung | Beispiel | Wann |
|---|---|---|---|
| 0 dB | höchstens ca. 1 dB | 3 mV bleiben ca. 3 mV | Mikrofon → Mikrofoneingang, Line → Line-Eingang |
| −34 dB, LINE → MIC | ca. 34 dB | aus 0,3 V werden ca. 6 mV | Line-Gerät an INPUT, aber Mikrofoneingang an OUTPUT oder SEND |

Fein eingestellt wird mit GAIN an den angeschlossenen Geräten. Danach RETURN mit RETURN LEVEL an INPUT angleichen.

### FINE und Brummen

Die beiden Hälften eines Doppelpotis laufen nie ganz gleich, laut Datenblatt bis zu 3 dB auseinander. In Zwischenstellungen wird eine Störung auf dem Kabel deshalb etwas schlechter unterdrückt. Gerechnet mit gestreuten Toleranzen (±20 % je Hälfte) macht 1 mV Störung zwischen den Massen am OUTPUT in 95 % der Fälle weniger als 44 µV, bei COARSE −20 dB weniger als 23 µV. DRY ist davon nicht betroffen.

## Masse: Ground Loop Breaker

SEND und RETURN hängen am selben Bearbeitungsgerät und haben eine eigene Masse (LOOP_GND). Sie ist über R4, C1 und D1 bis D4 mit GND verbunden.

| Fall | Wirksames Bauteil | Ergebnis |
|---|---|---|
| Masseschleife, ca. 1 mV | R4 | Strom sinkt von 10 mA auf ca. 0,01 mA |
| Bearbeitungsgerät ohne Schutzleiter, ca. 0,16 mA | R4 | ca. 16 mV zwischen den Massen |
| Funk ab etwa 1 MHz | C1 | nur noch ca. 16 Ω zwischen den Massen |
| Spannung über etwa 1,2 V | D1 bis D4 | Dioden leiten und schützen R4 |

Bei vier Boxen liegen die Verbindungen parallel, aus 100 Ω werden zusammen 25 Ω. Das bremst die Masseschleife weiterhin auf etwa ein 250stel.
