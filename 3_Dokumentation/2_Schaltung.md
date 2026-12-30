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

Gezeichnet sind SW5 auf 0 dB, SEND ON, SW1 auf DRY und SW4 auf −20 dB. Leitungen, die sich ohne Punkt kreuzen, sind nicht verbunden.

## Anschlüsse

| Anschluss | Buchse | Pin 1 | Pin 2 | Pin 3 |
|---|---|---|---|---|
| INPUT | Kombi XLR/Klinke, oben | GND | Ton + | Ton − |
| RETURN | Kombi XLR/Klinke, oben | LOOP_GND | Ton + | Ton − |
| SEND | XLR male und Klinke, unten | LOOP_GND | Ton + | Ton − |
| OUTPUT | XLR male und Klinke, unten | GND | Ton + | Ton − |

- **XLR und Klinke** liegen an jedem Anschluss parallel und führen dasselbe Signal. Schaft ist Pin 1, Spitze ist Pin 2, Ring ist Pin 3. Die Schaltkontakte der Klinken bleiben frei.
- **Zwei Platinen:** Die Schaltung sitzt auf der Schalterplatine, Buchsen, D1 bis D4, R4, C1 und JP1 auf der Buchsenplatine, siehe [Aufteilung](10_Konzept_V23.md).
- **SEND-Klinke:** Ihr Schaft liegt auf LOOP_GND und darf ein Metallgehäuse nicht berühren. Deshalb wird die Neutrik NMJ6HFD2-AU verwendet: Gewinde, Scheibe und Mutter sind aus Kunststoff. Ein Metallring wie bei der NMJ6HCD2 kann Kontakt zum Schaft haben und den Ground Loop Breaker überbrücken, dann kann es brummen. OUTPUT bekommt denselben Typ. Nötig ist es dort nicht, weil GND ohnehin am Gehäuse liegt.
- **Gehäusekontakt G** der XLR- und Kombibuchsen: bei INPUT und OUTPUT mit GND verbunden, bei SEND und RETURN frei.

## Bauteile

| Teil | Wert | Aufgabe | Warum so gewählt |
|---|---|---|---|
| SW1 | zweipoliger Umschalter (DPDT ON-ON), Gold (Nidec ATE2D-2M3-10-Z) | wählt DRY oder WET für OUTPUT | zweipolig, damit Pin 2 und 3 gemeinsam schalten. Gold, weil Silberkontakte bei schwachen Mikrofonsignalen mit der Zeit knacken können |
| SW3 | wie SW1 | SEND an oder auf Masse | Masse statt offen, damit der Eingang der Bearbeitung ruhig bleibt |
| SW4 | wie SW1 | COARSE: 0 dB oder −20 dB | bei 0 dB liegt nur der Schalter im Weg |
| SW5 | wie SW1 | INPUT: 0 dB oder −34 dB | sitzt vor der Aufteilung, damit SEND und OUTPUT denselben Pegel bekommen |
| RV1 | 10 kΩ logarithmisch (CTR R09542N0-FB12.5A7.0-A103-005) | FINE: stellt RETURN stufenlos ein | liegt quer zwischen Pin 2 und 3, dadurch bleiben beide Leitungen gleich, siehe [Brummen](9_Brummen.md#fine-und-brummen). Der Schleifer ist mit dem rechten Ende verbunden: Verliert er kurz Kontakt, wird es lauter, aber keine Leitung ist offen |
| R18, R19 | 300 Ω, 1 % | Vorwiderstände für FINE | ohne sie könnte FINE nichts absenken. **Größere Werte:** Auch wenn FINE ganz rechts steht, also so laut wie möglich, wäre WET leiser. Mit 300 Ω gehen dort nur [wenige dB](8_Pegel.md#return-level-coarse-und-fine) verloren. **Kleinere Werte:** weniger Verlust, aber das Gerät an RETURN müsste mehr Strom liefern, wenn FINE weit links steht. Siehe [Vergleich](6_Alternativen.md#fine-wie-der-pegel-eingestellt-wird). Bauform 1206 wegen der Wärme bei lautem Line-Pegel |
| R1, R2 | 10 kΩ, 0,1 % | dämpfen RETURN bei COARSE −20 dB | RETURN sieht dort mindestens 20 kΩ, das vertragen auch Pedale |
| R7, R8 | 4,7 kΩ, 1 % | dämpfen INPUT bei −34 dB | belasten Line-Geräte nur mit etwa 10 kΩ |
| R9 | 220 Ω, 1 % | bildet mit R7 und R8 den Spannungsteiler | macht aus Line etwa Mikrofonpegel und verhält sich am Ausgang ähnlich wie ein Mikrofon |
| C2, C3 | 22 µF, 63 V, Elko, [nachgemessen](7_Nachbauen.md#2-elkos-prüfen) | halten 48 V vom Gerät an OUTPUT ab | 63 V, weil Phantomspeisung 48 V hat. 22 µF, damit Bässe durchgehen. |
| C4, C5 | 22 µF, 63 V, Elko | halten 48 V vom Gerät an SEND ab | wie C2 und C3 |
| R10, R11 | 22 kΩ, 1 % | halten den Ausgangszweig auf 0 V | leiten den Leckstrom der Elkos ab, damit das Umschalten leise bleibt |
| R12, R13 | 22 kΩ, 1 % | halten den INPUT-Zweig auf 0 V | wie R10 und R11 |
| R14 bis R17 | 10 Ω, stoßfest (Panasonic ERJ-P08) | begrenzen den Strom, wenn sich C2 bis C5 entladen | siehe [Schutzkonzept](5_Schutzkonzept.md) |
| D5 bis D8 | SMF15CA | begrenzen die Spannung an den Geräten | siehe [Schutzkonzept](5_Schutzkonzept.md) |
| R4 | 100 Ω, 1 % | verbindet LOOP_GND mit GND | siehe [Ground Loop Breaker](9_Brummen.md#masse-ground-loop-breaker) |
| C1 | 10 nF, 50 V | verbindet den Schirm für Funkfrequenzen | siehe [Ground Loop Breaker](9_Brummen.md#masse-ground-loop-breaker) |
| D1 bis D4 | S3MA (3 A, 1000 V) | begrenzen die Spannung zwischen den Massen | zwei in Reihe pro Richtung, damit sie im Normalbetrieb nicht leiten |
| JP1 | Lötbrücke, offen | verbindet die Massen direkt | Reserve, falls der Ground Loop Breaker in einem Aufbau nicht hilft |

## Mehr dazu

- [Pegel](8_Pegel.md): Dämpfung in jeder Stellung, Regelweg von FINE, Last an RETURN
- [Brummen](9_Brummen.md): warum FINE quer liegt, Ground Loop Breaker, Grenzen
