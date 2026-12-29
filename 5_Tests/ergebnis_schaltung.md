# Testbericht Schaltung

Alle Werte sind aus der Platinendatei berechnet, nicht gemessen. Annahmen: Quelle 150 Ω, Mikrofoneingänge 3 kΩ. Kapazitives Übersprechen ist nicht enthalten.

## Pegel bei 1 kHz in allen Schalterstellungen

| INPUT | COARSE | SEND | SOURCE | INPUT → OUTPUT | INPUT → SEND | RETURN → OUTPUT (FINE rechts / Mitte / links) |
|---|---|---|---|---|---|---|
| MIC | 0 dB | ON | INPUT | −1,1 dB | −1,1 dB | kein Ton |
| MIC | 0 dB | ON | RETURN | kein Ton | −0,6 dB | −0,7 dB / −0,7 dB / −0,7 dB |
| MIC | 0 dB | OFF | INPUT | −0,7 dB | kein Ton | kein Ton |
| MIC | 0 dB | OFF | RETURN | kein Ton | kein Ton | −0,7 dB / −0,7 dB / −0,7 dB |
| MIC | −20 dB | ON | INPUT | −1,1 dB | −1,1 dB | kein Ton |
| MIC | −20 dB | ON | RETURN | kein Ton | −0,6 dB | −20,1 dB / −33,0 dB / −52,9 dB |
| MIC | −20 dB | OFF | INPUT | −0,7 dB | kein Ton | kein Ton |
| MIC | −20 dB | OFF | RETURN | kein Ton | kein Ton | −20,1 dB / −33,0 dB / −52,9 dB |
| LINE | 0 dB | ON | INPUT | −34,2 dB | −34,2 dB | kein Ton |
| LINE | 0 dB | ON | RETURN | kein Ton | −33,7 dB | −0,7 dB / −0,7 dB / −0,7 dB |
| LINE | 0 dB | OFF | INPUT | −33,7 dB | kein Ton | kein Ton |
| LINE | 0 dB | OFF | RETURN | kein Ton | kein Ton | −0,7 dB / −0,7 dB / −0,7 dB |
| LINE | −20 dB | ON | INPUT | −34,2 dB | −34,2 dB | kein Ton |
| LINE | −20 dB | ON | RETURN | kein Ton | −33,7 dB | −20,1 dB / −33,0 dB / −52,9 dB |
| LINE | −20 dB | OFF | INPUT | −33,7 dB | kein Ton | kein Ton |
| LINE | −20 dB | OFF | RETURN | kein Ton | kein Ton | −20,1 dB / −33,0 dB / −52,9 dB |

## Prüfungen

| Prüfung | Ergebnis | |
|---|---|---|
| Bypass nur mit passender Quelle | in allen 16 Stellungen kommt am OUTPUT genau die gewählte Quelle an | ok |
| SEND abschaltbar | SEND führt nur bei ON Ton | ok |
| Verlust INPUT MIC | −0,7 dB | ok |
| Zusatzverlust durch SEND ON | 0,4 dB (PDF: 0,4 bis 1,3 dB) | ok |
| LINE-Dämpfung, SEND ON | −34,2 dB | ok |
| LINE-Dämpfung, SEND OFF | −33,7 dB | ok |
| COARSE −20 dB mit FINE | −20,1 dB bis −52,9 dB | ok |
| Frequenzgang 20 Hz bis 20 kHz | größte Abweichung 0,22 dB | ok |
| Phase | Pin 2 bleibt Pin 2, nichts wird verpolt | ok |
| Brummen auf RETURN, COARSE 0 dB | 1 mV Störung zwischen den Massen → 95 % unter 26 µV (gestreute Toleranzen) | ok |
| Brummen auf RETURN, COARSE −20 dB | 1 mV Störung zwischen den Massen → 95 % unter 7 µV (gestreute Toleranzen) | ok |
| Brummen im Bypass, SEND OFF | höchstens 0,00 µV | ok |

## Sollwerte für das Multimeter (Box ohne Kabel)

Ein Multimeter zeigt an D1 bis D8 bei kleiner Messspannung nichts an, deshalb sind die Dioden nicht enthalten.

| Messung | Schalter | Soll |
|---|---|---|
| LOOP_GND gegen GND | beliebig | 100 Ω |
| INPUT Pin 2 gegen Pin 3 | LINE, SEND ON, SOURCE INPUT | 9,6 kΩ |
| INPUT Pin 2 gegen Pin 1 | MIC, SEND ON, SOURCE INPUT | 7,2 kΩ |
| INPUT Pin 2 gegen Pin 1 | MIC, SEND ON, SOURCE RETURN | 13,0 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20, FINE rechts, SOURCE RETURN | 7,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20, FINE links, SOURCE RETURN | 6,6 kΩ |
| SEND und OUTPUT, Pin 2 oder 3 gegen Pin 1 | beliebig | kein fester Wert, Elkos laden sich auf |

## Ein Bauteil fällt aus

Verglichen wird der Bypass (MIC, SEND ON, SOURCE INPUT) und der Weg über den PC (COARSE −20 dB, FINE rechts). Aufgeführt sind nur Fehler, die mehr als 1 dB ändern.

| Bauteil | Fehler | Bypass | RETURN |
|---|---|---|---|
| R1 | offen | unverändert | −7,3 dB |
| R1 | Kurzschluss | unverändert | +9,3 dB |
| R2 | offen | unverändert | −7,3 dB |
| R2 | Kurzschluss | unverändert | +9,3 dB |
| R3 | offen | unverändert | +9,4 dB |
| R10 | Kurzschluss | −5,9 dB | −2,5 dB |
| R11 | Kurzschluss | −5,9 dB | −2,5 dB |
| R12 | Kurzschluss | −5,9 dB | unverändert |
| R13 | Kurzschluss | −5,9 dB | unverändert |
| R14 | offen | −6,0 dB | −10,5 dB |
| R15 | offen | −6,0 dB | −10,5 dB |
| C2 | offen | −6,0 dB | −10,5 dB |
| C3 | offen | −6,0 dB | −10,5 dB |
| D5 | Kurzschluss | −5,9 dB | −2,5 dB |
| D6 | Kurzschluss | −5,9 dB | −2,5 dB |
| D7 | Kurzschluss | −2,2 dB | unverändert |
| D8 | Kurzschluss | −2,2 dB | unverändert |

## 48 V an einer Buchse, danach Kurzschluss von Pin 2 und 3 nach Pin 1

Je 16 Schalterstellungen, schlimmster Wert. TVS mit 18,5 V Durchbruch gerechnet (oberes Ende).

| 48 V an | Spitze an Mikrofon oder Interface-Ausgang | Spitze an Mischpult- oder Interface-Eingang | größte falsche Polung C2 bis C5 | Spitzenleistung R14 bis R17 |
|---|---|---|---|---|
| INPUT | 0 V | 19 V | 19 V | 0 W |
| SEND | 19 V | 19 V | 8 V | 179 W |
| RETURN | 0 V | 19 V | 19 V | 0 W |
| OUTPUT | 21 V | 19 V | 8 V | 58 W |

Ausgewertete Simulationen: 64 von 64.

## Ergebnis

Alle Prüfungen bestanden.
