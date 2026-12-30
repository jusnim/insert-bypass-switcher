# Testbericht Schaltung

Alle Werte sind aus der Platinendatei berechnet, nicht gemessen. Annahmen: Quelle 150 Ω, Mikrofoneingänge 3 kΩ, FINE 10 kΩ logarithmisch mit 15 % bei halber Drehung, C2 und C3 höchstens 4 % auseinander. Kapazitives Übersprechen ist nicht enthalten.

## Pegel bei 1 kHz in allen Schalterstellungen

| INPUT | COARSE | SEND | SOURCE | INPUT → OUTPUT | INPUT → SEND | RETURN → OUTPUT (FINE rechts / Mitte / links) |
|---|---|---|---|---|---|---|
| 0 dB | 0 dB | ON | INPUT | −1,1 dB | −1,1 dB | kein Ton |
| 0 dB | 0 dB | ON | RETURN | kein Ton | −0,6 dB | −2,6 dB / −5,0 dB / −37,7 dB |
| 0 dB | 0 dB | OFF | INPUT | −0,7 dB | kein Ton | kein Ton |
| 0 dB | 0 dB | OFF | RETURN | kein Ton | kein Ton | −2,6 dB / −5,0 dB / −37,7 dB |
| 0 dB | −20 dB | ON | INPUT | −1,1 dB | −1,1 dB | kein Ton |
| 0 dB | −20 dB | ON | RETURN | kein Ton | −0,6 dB | −20,4 dB / −27,0 dB / −66,4 dB |
| 0 dB | −20 dB | OFF | INPUT | −0,7 dB | kein Ton | kein Ton |
| 0 dB | −20 dB | OFF | RETURN | kein Ton | kein Ton | −20,4 dB / −27,0 dB / −66,4 dB |
| −34 dB | 0 dB | ON | INPUT | −34,2 dB | −34,2 dB | kein Ton |
| −34 dB | 0 dB | ON | RETURN | kein Ton | −33,7 dB | −2,6 dB / −5,0 dB / −37,7 dB |
| −34 dB | 0 dB | OFF | INPUT | −33,7 dB | kein Ton | kein Ton |
| −34 dB | 0 dB | OFF | RETURN | kein Ton | kein Ton | −2,6 dB / −5,0 dB / −37,7 dB |
| −34 dB | −20 dB | ON | INPUT | −34,2 dB | −34,2 dB | kein Ton |
| −34 dB | −20 dB | ON | RETURN | kein Ton | −33,7 dB | −20,4 dB / −27,0 dB / −66,4 dB |
| −34 dB | −20 dB | OFF | INPUT | −33,7 dB | kein Ton | kein Ton |
| −34 dB | −20 dB | OFF | RETURN | kein Ton | kein Ton | −20,4 dB / −27,0 dB / −66,4 dB |

## Prüfungen

| Prüfung | Ergebnis | |
|---|---|---|
| Bypass nur mit passender Quelle | in allen 16 Stellungen kommt am OUTPUT genau die gewählte Quelle an | ok |
| SEND abschaltbar | SEND führt nur bei ON Ton | ok |
| Verlust INPUT 0 dB | −0,7 dB | ok |
| DRY mit SEND ON | −1,1 dB | ok |
| Zusatzverlust durch SEND ON | 0,4 dB (erwartet: 0,4 bis 1,3 dB) | ok |
| INPUT −34 dB, SEND ON | −34,2 dB | ok |
| INPUT −34 dB, SEND OFF | −33,7 dB | ok |
| FINE bei COARSE 0 dB | 0 %: −37,7 dB, 25 %: −10,3 dB, 50 %: −5,0 dB, 100 %: −2,6 dB | ok |
| FINE bei COARSE −20 dB | 0 %: −66,4 dB, 25 %: −36,0 dB, 50 %: −27,0 dB, 100 %: −20,4 dB | ok |
| FINE einstellbar, COARSE 0 dB | wird nach rechts nie leiser; oberhalb von −20 dB höchstens 1,8 dB je 2° Drehung, auch im ungünstigsten Fall der Kennlinie | ok |
| FINE einstellbar, COARSE −20 dB | wird nach rechts nie leiser; oberhalb von −50 dB höchstens 2,5 dB je 2° Drehung, auch im ungünstigsten Fall der Kennlinie | ok |
| 3D-Ansicht rechnet mit derselben Kennlinie | 25 Stützstellen | ok |
| Frequenzgang 20 Hz bis 20 kHz | größte Abweichung 0,22 dB | ok |
| Phase | Pin 2 bleibt Pin 2, nichts wird verpolt | ok |
| Brummen auf RETURN, COARSE 0 dB | 1 mV Störung zwischen den Massen → 95 % unter 2,5 µV in der ungünstigsten Stellung von FINE (0 %). Grenze 5 µV | ok |
| Brummen auf RETURN, COARSE −20 dB | 1 mV Störung zwischen den Massen → 95 % unter 0,4 µV in der ungünstigsten Stellung von FINE (0 %). Grenze 1 µV | ok |
| Brummen mit Pedal (Mono-Klinke, 1 kΩ), COARSE −20 dB | 1 mV Störung zwischen den Massen → 95 % unter 7,8 µV in der ungünstigsten Stellung von FINE (100 %). Grenze 10 µV | ok |
| Brummen, Elkos ungeprüft (±20 %), COARSE 0 dB | 95 % unter 23,0 µV. Grenze 35 µV | ok |
| Brummen, Elkos ungeprüft (±20 %), COARSE −20 dB | 95 % unter 3,7 µV. Grenze 5 µV | ok |
| Brummen im Bypass, SEND OFF | höchstens 0,00 µV | ok |
| Last an RETURN, COARSE 0 dB | mindestens 600 Ω. Grenze 600 Ω | ok |
| Last an RETURN, COARSE −20 dB | mindestens 20600 Ω. Grenze 20000 Ω | ok |
| Leistung R18 und R19 | 32 mW bei +20 dBu an RETURN, COARSE 0 dB, FINE ganz links. Grenze 125 mW | ok |
| Leistung FINE | höchstens 0,5 mW bei dauerhaft +4 dBu an RETURN, COARSE 0 dB, Quelle fast 0 Ω; bei +16 dBu 8 mW. Grenze 2 mW, weniger als ein Zehntel des Datenblattwerts (25 mW), weil der Strom weit links nur durch einen kleinen Teil der Bahn fließt | ok |

## Sollwerte für das Multimeter (Box ohne Kabel)

Ein Multimeter zeigt an D1 bis D8 bei kleiner Messspannung nichts an, deshalb sind die Dioden nicht enthalten.

| Messung | Schalter | Soll |
|---|---|---|
| LOOP_GND gegen GND | beliebig | 100 Ω |
| INPUT Pin 2 gegen Pin 3 | INPUT −34 dB, SEND ON, SOURCE INPUT | 9,6 kΩ |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, SEND ON, SOURCE INPUT | 7,2 kΩ |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, SEND ON, SOURCE RETURN | 13,0 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20, FINE rechts, SOURCE RETURN | 28,7 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20, FINE links, SOURCE RETURN | 20,6 kΩ |
| SEND und OUTPUT, Pin 2 oder 3 gegen Pin 1 | beliebig | kein fester Wert, Elkos laden sich auf |

## Ein Bauteil fällt aus

Verglichen wird der Bypass (INPUT 0 dB, SEND ON, SOURCE INPUT) und der Weg über RETURN (COARSE −20 dB, FINE rechts). Aufgeführt sind nur Fehler, die mehr als 1 dB ändern.

| Bauteil | Fehler | Bypass | RETURN |
|---|---|---|---|
| R1 | offen | unverändert | −6,2 dB |
| R1 | Kurzschluss | unverändert | +12,0 dB |
| R2 | offen | unverändert | −6,2 dB |
| R2 | Kurzschluss | unverändert | +12,0 dB |
| R10 | Kurzschluss | −5,9 dB | −5,1 dB |
| R11 | Kurzschluss | −5,9 dB | −5,1 dB |
| R12 | Kurzschluss | −5,9 dB | unverändert |
| R13 | Kurzschluss | −5,9 dB | unverändert |
| R14 | offen | −6,0 dB | −9,4 dB |
| R15 | offen | −6,0 dB | −9,4 dB |
| R18 | offen | unverändert | −6,2 dB |
| R19 | offen | unverändert | −6,2 dB |
| C2 | offen | −6,0 dB | −9,4 dB |
| C3 | offen | −6,0 dB | −9,4 dB |
| D5 | Kurzschluss | −5,9 dB | −5,1 dB |
| D6 | Kurzschluss | −5,9 dB | −5,1 dB |
| D7 | Kurzschluss | −2,2 dB | unverändert |
| D8 | Kurzschluss | −2,2 dB | unverändert |

## 48 V an einer Buchse, danach Kurzschluss von Pin 2 und 3 nach Pin 1

Je 16 Schalterstellungen mit FINE links, Mitte und rechts, schlimmster Wert. TVS mit 18,5 V Durchbruch (oberes Ende) und Elkos mit 1,2 Ω Innenwiderstand. Leiten die TVS früher und haben die Elkos weniger, werden es an R14 bis R17 etwa 80 W (OUTPUT) und 210 W (SEND).

| 48 V an | Spitze an Gerät an INPUT oder RETURN | Spitze an Gerät an SEND oder OUTPUT | größte falsche Polung C2 bis C5 | Spitzenleistung R14 bis R17 |
|---|---|---|---|---|
| INPUT | 0 V | 19 V | 19 V | 0 W |
| SEND | 19 V | 19 V | 8 V | 179 W |
| RETURN | 0 V | 16 V | 19 V | 0 W |
| OUTPUT | 21 V | 19 V | 8 V | 58 W |

Ausgewertete Simulationen: 192 von 192.

## Ergebnis

Alle Prüfungen bestanden.
