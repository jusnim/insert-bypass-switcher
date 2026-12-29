# Was kaputtgehen kann und was dagegen hilft

Stand: V17, 29.12.2026. Alle Werte sind gerechnet oder mit ngspice simuliert, nicht gemessen.
"Vorschlag" heißt: noch **nicht** auf der Platine.

| Nr. | Fehlerfall | Folge | Schutz heute | Vorschlag |
|---|---|---|---|---|
| 1 | 48 V liegen an OUTPUT oder SEND, dann berühren Pin 2 und 3 Masse (Kabel stecken, falscher Stecker) | C2 bis C5 entladen sich nach innen: kurz bis ca. −48 V am angeschlossenen Mikrofon oder Interface-Ausgang | keiner, nur Hinweis "NO PHANTOM POWER" | **A: Klemmdioden und 10 Ω** |
| 2 | 48 V kommen durch falsche Verkabelung an INPUT oder RETURN | C2 bis C5 werden falsch herum geladen und können ausfallen | das speisende Gerät begrenzt den Strom (6,8 kΩ pro Leitung) | **B: bipolare Elkos** |
| 3 | Netzfehler oder großer Ausgleichsstrom zwischen PC und Mischpult | Strom läuft durch D1 bis D4. Brennen sie oder die Leiterbahn durch, fehlt die Begrenzung auf ca. 1,2 V | V17: Leiterbahn 1,2 statt 0,4 mm, Dioden massiv angebunden | **C: stärkere Dioden** |
| 4 | Lautsprecherausgang an INPUT, Stellung MIC | volle Spannung geht an Interface und Mischpult | nur Hinweis in der Anleitung | **D: Aufdruck** |
| 5 | Lautsprecherausgang an INPUT, Stellung LINE | bei 28 V nur ca. 0,04 W in R7 und R8. Trotzdem nicht machen: Bei Brückenendstufen schließt Pin 1 den Ausgang kurz | R7, R8 | **D: Aufdruck** |
| 6 | Pin 1 von SEND oder RETURN berührt das Metallgehäuse | Ground Loop Breaker überbrückt, es kann brummen; kein Schaden | Kunststoffring an der SEND-Klinke | vor dem Einbau messen |
| 7 | Metallgehäuse hat keine festgelegte Verbindung zu GND | Schirmung wirkt schlecht. Über Schrauben und Lack entsteht Kontakt nur zufällig | keiner | **E: fester Gehäusekontakt** |
| 8 | Zug an Kabeln oder Schlag auf einen Hebel | Lötstellen reißen, denn die Schalter haben kein Gewinde | vier Abstandshalter | **F: Zugentlastung, Schutzbügel** |
| 9 | Elkos altern | Bässe werden dünner, beide Leitungen ungleich | 63 V, 105 °C | bei Verdacht C2 bis C5 tauschen |

## Vorschläge

### A: Klemmdioden und 10 Ω (wichtigster Punkt)

Je eine bidirektionale TVS-Diode mit 15 V Sperrspannung (z. B. SMAJ15CA) von OUT2, OUT3, SND2 und SND3 nach GND. Dazu je 10 Ω zwischen dem Elko und diesem Knoten. Zusammen acht Teile.

Simuliert: 48 V liegen an OUTPUT, dann werden Pin 2 und 3 mit Masse verbunden.

| Aufbau | Spitze am Gerät | Strom aus dem Elko |
|---|---|---|
| wie jetzt, RETURN mit COARSE 0 dB | −48 V | 0,5 A |
| wie jetzt, RETURN mit COARSE −20 dB | −1,4 V | 0,02 A |
| nur Klemmdioden | −33 V | 26 A |
| Klemmdioden und 10 Ω | −19 V | 2,7 A |
| Klemmdioden und 47 Ω | −18 V | 0,6 A |

Annahmen: 100 Ω Quellwiderstand pro Leitung am Gerät, vereinfachtes Diodenmodell, ohne RV1 und R3. 47 Ω senken die Spitze kaum weiter, rauschen aber mehr als 10 Ω. Symmetrische Line-Pegel bis +24 dBu (8,7 V Spitze pro Leitung) bleiben unter 15 V.

### B: Bipolare Elkos

22 µF / 63 V bipolar statt C2 bis C5. Sie vertragen beide Richtungen, sind aber meist größer. Platz und Verfügbarkeit sind nicht geprüft.

### C: Stärkere Dioden

3-A- oder 5-A-Typen statt M7 (1 A). Einen echten Netzkurzschluss mit über 100 A halten auch sie nicht sicher aus. Dagegen hilft nur der angeschlossene Schutzleiter. **Die Box schützt nicht vor einem Stromschlag.**

### D: Aufdruck

"NO SPEAKER / NO 48V" neben INPUT auf dem Gehäuse.

### E: Gehäusekontakt

Ein Schraubloch mit blankem GND-Ring, die anderen drei isoliert. So ist GND an genau einer Stelle mit dem Metallgehäuse verbunden.

### F: Mechanik

Kabel an der Platine mit Kabelbinder oder Heißkleber sichern. Schutzbügel für OUTPUT SOURCE.
