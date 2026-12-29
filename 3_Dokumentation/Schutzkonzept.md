# Was kaputtgehen kann und was dagegen hilft

Stand: V18, 29.12.2026. Alle Werte sind gerechnet oder mit ngspice simuliert, nicht gemessen.


| Nr. | Fehlerfall | Folge | Schutz in V18 | Offen |
|---|---|---|---|---|
| 1 | 48 V liegen an OUTPUT oder SEND, dann berühren Pin 2 und 3 Masse (Kabel stecken, falscher Stecker) | C2 bis C5 entladen sich nach innen: kurz bis ca. −48 V am angeschlossenen Mikrofon oder Interface-Ausgang | **A:** D5 bis D8 und R14 bis R17 begrenzen die Spitze auf ca. −18 bis −21 V | – |
| 2 | 48 V kommen durch falsche Verkabelung an INPUT oder RETURN | C2 bis C5 werden falsch herum geladen und können ausfallen | D5 bis D8 begrenzen die Spannung auf ca. 17 bis 19 V | **B:** falsche Polung bleibt möglich |
| 3 | Netzfehler oder großer Ausgleichsstrom zwischen PC und Mischpult | Strom läuft durch D1 bis D4. Brennen sie oder die Leiterbahn durch, fehlt die Begrenzung auf ca. 1,2 V | **C:** S3MA (3 A) statt M7 (1 A), Leiterbahn 1,2 mm | echter Netzkurzschluss |
| 4 | Lautsprecherausgang an INPUT, Stellung MIC | volle Spannung geht an Interface und Mischpult | Hinweis auf der Platine und in der Anleitung | **D:** Aufdruck am Gehäuse |
| 5 | Lautsprecherausgang an INPUT, Stellung LINE | bei 28 V nur ca. 0,04 W in R7 und R8. Trotzdem nicht machen: Bei Brückenendstufen schließt Pin 1 den Ausgang kurz | R7, R8 | **D:** Aufdruck am Gehäuse |
| 6 | Pin 1 von SEND oder RETURN berührt das Metallgehäuse | Ground Loop Breaker überbrückt, es kann brummen; kein Schaden | Kunststoffring an der SEND-Klinke | vor dem Einbau messen |
| 7 | Metallgehäuse hat keine festgelegte Verbindung zu GND | Schirmung wirkt schlecht. Über Schrauben und Lack entsteht Kontakt nur zufällig | **E:** blanker GND-Ring an H1 | – |
| 8 | Zug an Kabeln oder Schlag auf einen Hebel | Lötstellen reißen, denn die Schalter haben kein Gewinde | vier Abstandshalter | **F:** Zugentlastung, Schutzbügel |
| 9 | Elkos altern | Bässe werden dünner, beide Leitungen ungleich | 63 V, 105 °C | bei Verdacht C2 bis C5 tauschen |

## Einzelheiten

### A: Klemmdioden und 10 Ω

Zwischen jedem Elko (C2 bis C5) und dem Schalter liegen 10 Ω (R14 bis R17). Dahinter begrenzt je eine bidirektionale TVS-Diode SMF15CA (D5 bis D8) die Spannung. An OUTPUT liegen die Dioden an GND, an SEND an LOOP_GND, damit der Entladestrom auf kurzem Weg zu Pin 1 zurückfließt.

Simuliert: 48 V liegen an, dann werden Pin 2 und 3 mit Pin 1 verbunden. Am INPUT oder RETURN hängt ein Gerät mit 100 Ω pro Leitung.

| Aufbau | Spitze am Gerät | Strom aus dem Elko |
|---|---|---|
| V17, OUTPUT, COARSE 0 dB | −48 V | 0,5 A |
| V18, OUTPUT | −19 bis −21 V | 2,8 A |
| V18, SEND | −18 bis −19 V | 2,8 A |

Der Widerstand nimmt dabei etwa 10 mJ auf, in der Spitze rund 80 W für Bruchteile einer Millisekunde. Verbaut ist deshalb ein 0,5-W-Typ. Seine Impulsfestigkeit ist nicht anhand des Datenblatts geprüft.

Symmetrische Line-Pegel bis +24 dBu (8,7 V Spitze pro Leitung) bleiben unter 15 V. Unsymmetrisch verzerrt es ab etwa +22 dBu.

### B: Bipolare Elkos

Nicht umgesetzt: Bei JLCPCB fand sich am 29.12.2026 kein passender Typ mit 22 µF und 63 V. Der einzige Treffer mit 50 V war nicht lieferbar.

### C: Stärkere Dioden

S3MA hat dasselbe Gehäuse wie M7. Einen Netzkurzschluss mit über 100 A hält auch sie nicht sicher aus. Dagegen hilft nur der angeschlossene Schutzleiter. **Die Box schützt nicht vor einem Stromschlag.**

### D: Aufdruck

"NO SPEAKER / NO 48V" neben INPUT auf dem Gehäuse, sobald die Front gezeichnet wird.

### E: Gehäusekontakt

H1 hat einen blanken GND-Ring. An den anderen drei Löchern hält die Massefläche 3 mm Abstand zur Lochmitte. Auch die Haltelaschen des Potis liegen auf GND: Berührt sein Metall die Front, ist das eine zweite Verbindung. Sie schadet nicht, denn beide führen zu GND.

### F: Mechanik

Kabel an der Platine mit Kabelbinder oder Heißkleber sichern. Schutzbügel für OUTPUT SOURCE.
