# Testbericht Szenarien

Alle Werte sind gerechnet, nicht gemessen. Zusätzlich zum [Grundtest](ergebnis_schaltung.md) enthalten: 10 m Kabel, 1 nF je Schutzdiode, 2 pF je offenem Schaltkontakt und zwischen RETURN und OUTPUT (angenommen).

## Alle Geräte in allen Stellungen

16 Schalterstellungen × 3 Stellungen von FINE × 6 Quellen an INPUT × 6 an RETURN × 5 Ziele an OUTPUT × 4 an SEND = **34560 Kombinationen**, jede bei 20 Hz bis 20 kHz.

| Prüfung | Ergebnis | |
|---|---|---|
| Aufbauten laut Anleitung | 15744 erlaubt, 18816 verboten (OUTPUT an unsymmetrischem Gerät, oder Pedal bei COARSE 0 dB, Cinch dort nur am Line-Eingang mit FINE rechts). Die nächsten Zeilen gelten für die erlaubten | Info |
| DRY, INPUT 0 dB | −0,1 bis −12,2 dB. Am leisesten: Keyboard Mono-Klinke 1 kΩ, OUTPUT an Mikrofoneingang 1,2 kΩ, SEND an Mikrofoneingang 1,5 kΩ | ok |
| DRY, INPUT −34 dB | −33,0 bis −37,0 dB | ok |
| WET, COARSE 0 dB, FINE rechts | −1,0 bis −6,7 dB. Am leisesten: Röhrengerät 600 Ω, OUTPUT an Mikrofoneingang 1,2 kΩ | ok |
| WET, COARSE −20 dB, FINE rechts | −13,2 bis −32,0 dB. Am leisesten: Pedal 10 kΩ, OUTPUT an Mikrofoneingang 1,2 kΩ | ok |
| WET, FINE links | überall leiser als −37,0 dB | ok |
| Klang DRY, 20 Hz bis 20 kHz | höchstens 1,20 dB Unterschied. Schlimmster Fall: Handy 30 Ω, OUTPUT an Mikrofoneingang 1,2 kΩ, SEND an Pedal, Ring offen | ok |
| Klang WET, OUTPUT an Mikrofoneingang | höchstens 0,73 dB, am stärksten bei 20 Hz. Schlimmster Fall: Interface symmetrisch 100 Ω, Mikrofoneingang 1,2 kΩ | ok |
| Klang WET, OUTPUT an Line-Eingang, COARSE 0 dB | höchstens 0,28 dB, am stärksten bei 20000 Hz. Schlimmster Fall: Cinch 1 kΩ, Line 20 kΩ | ok |
| Klang WET, OUTPUT an Line-Eingang, COARSE −20 dB | höchstens 1,87 dB, am stärksten bei 20000 Hz. Schlimmster Fall: Pedal 10 kΩ, Line 20 kΩ | ok |
| Übersprechen RETURN in DRY | höchstens −94 dB bei 1 kHz, −74 dB bei 10 kHz. Schlimmster Fall: Keyboard Mono-Klinke 1 kΩ an INPUT, Interface, nur Pin 2 aktiv an RETURN | ok |
| Übersprechen INPUT in WET | höchstens −55 dB bei 1 kHz, −53 dB bei 10 kHz. Schlimmster Fall: Handy 30 Ω an INPUT, Cinch 1 kΩ an RETURN | ok |
| Bedienfehler: Line-Quelle bei INPUT 0 dB an SEND mit Mikrofoneingang | INPUT ist in WET mit bis zu −40 dB zu hören, aber nur mit Cinch oder Pedal an RETURN. Richtig ist −34 dB | Info |
| Verboten: OUTPUT an unsymmetrischem Gerät, Ring offen | INPUT −34 dB senkt teils nur um 10 dB, FINE ganz links nur um 6 dB, Klang ändert sich um bis zu 5,2 dB, INPUT ist in WET mit bis zu −20 dB zu hören | Info |
| Verboten: OUTPUT mit Mono-Kabel | INPUT −34 dB senkt teils nur um 27 dB, FINE ganz links nur um 28 dB, Klang ändert sich um bis zu 5,6 dB, INPUT ist in WET mit bis zu −22 dB zu hören | Info |
| Zweites Rechenprogramm | 480 Pegel mit ngspice nachgerechnet, größte Abweichung 0,000 dB | ok |

## Echte Aufbauten

Empfohlene Schalterstellungen. Gesucht ist die Stellung von FINE, bei der WET so laut ist wie DRY. „pro 2°“ sagt, wie fein sich dort einstellen lässt.

| Aufbau | INPUT | COARSE | DRY am OUTPUT | FINE für gleiche Lautstärke | pro 2° | |
|---|---|---|---|---|---|---|
| Mikrofon → Mischpult, Interface als Bearbeitung | 0 dB | −20 dB | 4,2 mV | 10 % des Wegs | 1,2 dB | grob, Quelle an RETURN leiser stellen |
| dasselbe, Interface-Ausgang auf 0,3 V heruntergedreht | 0 dB | −20 dB | 4,2 mV | 24 % des Wegs | 0,6 dB | ok |
| Leises Mikrofon (1 mV), Interface auf −10 dBV | 0 dB | −20 dB | 0,8 mV | 8 % des Wegs | 1,7 dB | grob, Quelle an RETURN leiser stellen |
| dasselbe, Interface-Ausgang auf 0,1 V heruntergedreht | 0 dB | −20 dB | 0,8 mV | 19 % des Wegs | 0,4 dB | ok |
| Lautes Mikrofon (50 mV), Interface | 0 dB | −20 dB | 42 mV | 40 % des Wegs | 0,2 dB | ok |
| Mikrofon, Interface, Pedal direkt an RETURN | 0 dB | −20 dB | 4,2 mV | 24 % des Wegs | 0,6 dB | ok |
| Mikrofon, schwaches Pedal (10 kΩ, 0,1 V) | 0 dB | −20 dB | 4,2 mV | 74 % des Wegs | 0,1 dB | ok |
| Mikrofon, Bearbeitung mit Mikrofonpegel | 0 dB | 0 dB | 4,2 mV | 30 % des Wegs | 0,2 dB | ok |
| Studiogerät (Line) → Mikrofoneingang | −34 dB | −20 dB | 23 mV | 26 % des Wegs | 0,5 dB | ok |
| Keyboard → Mikrofoneingang, SEND über Interface zum Pedal | −34 dB | −20 dB | 4,9 mV | 26 % des Wegs | 0,6 dB | ok |
| Handy → Mikrofoneingang | −34 dB | −20 dB | 5,8 mV | 11 % des Wegs | 0,9 dB | ok |
| Studiogerät → Line-Eingang, Bearbeitung etwas lauter (+3 dB) | 0 dB | 0 dB | 1199 mV | 54 % des Wegs | 0,1 dB | ok |
| Studiogerät → Line-Eingang, Bearbeitung gleich laut | 0 dB | 0 dB | 1199 mV | 95 % des Wegs | 0,0 dB | ok |
| Cinch-Gerät als Bearbeitung → Line-Eingang | 0 dB | 0 dB | 1199 mV | 83 % des Wegs | 0,0 dB | ok |
| Röhrengerät als Bearbeitung → Line-Eingang | 0 dB | 0 dB | 1199 mV | 44 % des Wegs | 0,1 dB | ok |

**Pedal direkt an SEND**, Spannung am Pedal, während die Box auf DRY / WET steht: Line symmetrisch 100 Ω, INPUT 0 dB: 587 / 607 mV; Keyboard Mono-Klinke 1 kΩ, INPUT 0 dB: 170 / 274 mV; Line symmetrisch 100 Ω, INPUT −34 dB: 13 / 14 mV; Keyboard Mono-Klinke 1 kΩ, INPUT −34 dB: 32 / 118 mV. Pedale brauchen etwa 100 bis 1000 mV, deshalb direkt nur bei INPUT 0 dB.

## Brummen je nach Kabel

Je 1 mV Störung zwischen den Massen, alle Bauteile mit zufälliger Abweichung, 95 % der Fälle liegen darunter. OUTPUT an einem Mikrofoneingang.

| SEND | RETURN | DRY | WET, COARSE −20 dB | WET, COARSE 0 dB |
|---|---|---|---|---|
| Stereokabel | symmetrisch | 0,5 µV | 0,3 µV | 2,2 µV |
| Stereokabel | Pedal, Mono-Kabel | 0,5 µV | 7,8 µV | 278,1 µV |
| Pedal, Ring offen | symmetrisch | 0,1 µV | 0,3 µV | 2,2 µV |
| Pedal, Ring offen | Pedal, Mono-Kabel | 0,1 µV | 7,8 µV | 278,1 µV |
| Mono-Kabel (nicht erlaubt) | symmetrisch | 419,8 µV | 0,3 µV | 2,2 µV |
| Mono-Kabel (nicht erlaubt) | Pedal, Mono-Kabel | 419,8 µV | 7,8 µV | 278,0 µV |

| Prüfung | Ergebnis | |
|---|---|---|
| DRY mit unsymmetrischer Quelle (Keyboard, 0,3 V) | INPUT 0 dB: 51 µV, das sind 76 dB unter dem Ton. INPUT −34 dB: 0,4 µV | ok |
| DRY mit symmetrischer Quelle brummt mit erlaubten Kabeln nicht | höchstens 0,5 µV | ok |
| WET mit COARSE −20 dB brummt kaum, auch mit Pedal | höchstens 7,8 µV | ok |
| Beim Umschalten hängt keine Leitung in der Luft | OUTPUT und INPUT-Zweig werden auch mitten im Umschalten von 22 kΩ auf Masse gehalten | ok |
| Eigenrauschen | höchstens 0,81 µV, bei 5 mV Mikrofonsignal 76 dB darunter | ok |

## Findet das Multimeter Aufbaufehler?

182 einzelne Fehler: jeder Widerstand offen, kurzgeschlossen oder mit falschem Wert, Kabel vertauscht, vergessen oder kurzgeschlossen, Buchsen verwechselt, Schaltkontakte ohne Kontakt. Nur an den Buchsen gemessen fallen 129 davon auf, mit den Messungen an der Platine **182**.

| Messung | Soll | erlaubt |
|---|---|---|
| RETURN 1 – INPUT 1 | 100 Ω | 97 Ω bis 103 Ω |
| SEND 1 – INPUT 1 | 100 Ω | 97 Ω bis 103 Ω |
| OUTPUT 1 – INPUT 1 | 0 Ω | unter 2 Ω |
| INPUT 2 – INPUT 1, 0 dB, SEND ON, DRY | 7,2 kΩ | 7,0 kΩ bis 7,3 kΩ |
| RETURN 2 – RETURN 3, COARSE 0 dB, WET, FINE links | 610 Ω | 588 Ω bis 624 Ω |
| RETURN 2 – RETURN 3, COARSE −20 dB, WET, FINE rechts | 28,7 kΩ | 27,0 kΩ bis 30,3 kΩ |
| direkt an R9 | 218 Ω | 213 Ω bis 224 Ω |
| direkt an R14 | 10 Ω | 9 Ω bis 11 Ω |
| direkt an R15 | 10 Ω | 9 Ω bis 11 Ω |
| direkt an R16 | 10 Ω | 9 Ω bis 11 Ω |
| direkt an R17 | 10 Ω | 9 Ω bis 11 Ω |
| RETURN 2 – RETURN 3, COARSE −20 dB, WET, FINE Mitte | 22,0 kΩ | 21,1 kΩ bis 23,1 kΩ |
| SEND 2 – Lötpunkt 2 an der Platine | 0 Ω | unter 2 Ω |
| SEND 3 – Lötpunkt 3 an der Platine | 0 Ω | unter 2 Ω |
| RETURN 2 – Lötpunkt 2 an der Platine | 0 Ω | unter 2 Ω |
| OUTPUT 2 – Lötpunkt 2 an der Platine | 0 Ω | unter 2 Ω |
| OUTPUT 3 – Lötpunkt 3 an der Platine | 0 Ω | unter 2 Ω |
| SEND 1 – SEND 2 | offen | kein Durchgang |
| SEND 1 – SEND 3 | offen | kein Durchgang |
| SEND 2 – SEND 3 | offen | kein Durchgang |
| OUTPUT 1 – OUTPUT 2 | offen | kein Durchgang |
| OUTPUT 1 – OUTPUT 3 | offen | kein Durchgang |
| OUTPUT 2 – OUTPUT 3 | offen | kein Durchgang |
| INPUT 2 – R16 Schalterseite, SEND ON | 0 Ω | unter 2 Ω |
| INPUT 3 – R17 Schalterseite, SEND ON | 0 Ω | unter 2 Ω |

SEND und OUTPUT zeigen kurz Durchgang, bis die Elkos geladen sind. Alle Fehler der Liste werden gefunden. Elkos, C1 und Dioden prüft das nicht.

## Ergebnis

Gerechnet: 34560 Geräte und Stellungen, 480 Gegenproben, 15 Aufbauten, 4080 Brummfälle, 64 Umschaltmomente, 182 Aufbaufehler.

Alle Prüfungen bestanden.
