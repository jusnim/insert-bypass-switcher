# Was kaputtgehen kann und was dagegen hilft

Stand: V22, 30.12.2026. Die Schutzschaltung ist seit V18 gleich. V22 ändert nur den Pegelsteller von RETURN, die Spitzen bei 48 V sind nicht höher als vorher (192 Simulationen). Alle Werte sind gerechnet oder mit ngspice simuliert, nicht gemessen.


| Nr. | Fehlerfall | Folge | Schutz | Offen |
|---|---|---|---|---|
| 1 | 48 V liegen an OUTPUT oder SEND, dann berühren Pin 2 und 3 Masse (Kabel stecken, falscher Stecker) | C2 bis C5 entladen sich nach innen: kurz bis ca. −48 V am Gerät an INPUT oder RETURN | **A:** D5 bis D8 und R14 bis R17 begrenzen die Spitze auf ca. −18 bis −21 V | – |
| 2 | 48 V kommen durch falsche Verkabelung an INPUT oder RETURN | C2 bis C5 werden falsch herum geladen und können ausfallen | D5 bis D8 begrenzen die Spannung auf ca. 17 bis 19 V | **B:** falsche Polung bleibt möglich |
| 3 | Netzfehler oder großer Ausgleichsstrom zwischen den Geräten an SEND/RETURN und INPUT/OUTPUT | Strom läuft durch D1 bis D4. Brennen sie oder die Leiterbahn durch, fehlt die Begrenzung auf ca. 1,2 V | **C:** S3MA (3 A) statt M7 (1 A), Leiterbahn 1,2 mm | echter Netzkurzschluss |
| 4 | Endstufen-Ausgang (Lautsprecherausgang) an INPUT, Stellung 0 dB | volle Spannung geht an die Geräte an SEND und OUTPUT. Ab ca. 17 V Spitze leiten D5 bis D8 dauerhaft, werden heiß und können durchbrennen. Gilt auch für RETURN bei COARSE 0 dB | **D:** Aufdruck auf Gehäuse und Platine, Hinweis in der Anleitung | **G:** keine Sicherung |
| 5 | Endstufen-Ausgang (Lautsprecherausgang) an INPUT, Stellung −34 dB | bei 28 V nur ca. 0,04 W in R7 und R8. Trotzdem nicht machen: Bei Brückenendstufen schließt Pin 1 den Ausgang kurz | R7, R8, **D:** Aufdruck | – |
| 6 | Pin 1 von SEND oder RETURN berührt das Metallgehäuse, auch über Kontakt G oder das Steckergehäuse eines Kabels | Ground Loop Breaker überbrückt, es kann brummen; kein Schaden | SEND-Klinke NMJ6HFD2 mit Kunststoffgewinde, G frei lassen | messen: 100 Ω zwischen Pin 1 SEND und Gehäuse |
| 7 | Metallgehäuse hat keine festgelegte Verbindung zu GND | Schirmung wirkt schlecht. Über Schrauben und Lack entsteht Kontakt nur zufällig | **E:** blanker GND-Ring an H1 | – |
| 8 | Zug an Kabeln oder Schlag auf einen Hebel | Lötstellen reißen, denn die Schalter sind nicht mit der Front verschraubt | vier Abstandshalter | **F:** Zugentlastung |
| 9 | Elkos altern | Bässe werden dünner, beide Leitungen ungleich | 63 V, 105 °C | bei Verdacht C2 bis C5 tauschen |
| 10 | C2 und C3 weichen voneinander ab (±20 %) und das Bearbeitungsgerät hat keinen Schutzleiter | Brummen auf RETURN wird schlechter unterdrückt, gerechnet ca. 0,4 mV statt ca. 0,04 mV | Ground Loop Breaker, C2 und C3 nachgemessen | – |
| 11 | Sehr lauter Line-Pegel dauerhaft an RETURN, COARSE 0 dB, FINE weit links | über +4 dBu kann die Bahn des Potis FINE verschleißen, ab etwa +20 dBu ist die Grenze des Datenblatts (25 mW) erreicht. R18 und R19 halten | COARSE −20 dB verwenden | Endstufen siehe Nr. 4 |

## Einzelheiten

### A: Klemmdioden und 10 Ω

Zwischen jedem Elko (C2 bis C5) und dem Schalter liegen 10 Ω (R14 bis R17). Dahinter begrenzt je eine bidirektionale TVS-Diode SMF15CA (D5 bis D8) die Spannung. An OUTPUT liegen die Dioden an GND, an SEND an LOOP_GND, damit der Entladestrom auf kurzem Weg zu Pin 1 zurückfließt.

Simuliert: 48 V liegen an, dann werden Pin 2 und 3 mit Pin 1 verbunden. Am INPUT oder RETURN hängt ein Gerät mit 100 Ω pro Leitung.

| Aufbau | Spitze am Gerät | Strom aus dem Elko |
|---|---|---|
| V17, OUTPUT, COARSE 0 dB | −48 V | 0,5 A |
| V18, OUTPUT | −19 bis −21 V | 2,8 A |
| V18, SEND | −18 bis −19 V | 2,8 A |

Die Widerstände nehmen in der Spitze kurz bis zu 58 W (OUTPUT) auf, an SEND bei SEND OFF bis zu 179 W. Seit V19 ist deshalb ein stoßfester Typ vorgesehen (Panasonic ERJ-P08, 0,66 W). Das Datenblatt nennt aber keine Grenze für so kurze Impulse. Nach einem solchen Fehler R14 bis R17 nachmessen: 10 Ω.

Symmetrische Line-Pegel bis +24 dBu (8,7 V Spitze pro Leitung) bleiben unter 15 V. Unsymmetrisch verzerrt es ab etwa +22 dBu.

### B: Bipolare Elkos

Nicht umgesetzt: Bei JLCPCB fand sich am 29.12.2026 kein passender Typ mit 22 µF und 63 V. Der einzige Treffer mit 50 V war nicht lieferbar.

### C: Stärkere Dioden

S3MA hat dasselbe Gehäuse wie M7. Einen Netzkurzschluss mit über 100 A hält auch sie nicht sicher aus. Dagegen hilft nur der angeschlossene Schutzleiter. **Die Box schützt nicht vor einem Stromschlag.**

### D: Aufdruck

Auf der Oberseite hinter INPUT und RETURN und auf der Rückseite der Platine steht:

> **MIC / LINE LEVEL ONLY**
> **NO POWER AMP OUTPUTS · NO 48V**

Das Wort „Speaker“ fehlt absichtlich: Auch ein erlaubter Line-Ausgang führt oft zu einem Lautsprecher, nämlich zu einer Aktivbox. „Power amp“ meint nur die Endstufe.

### E: Gehäusekontakt

H1 hat einen blanken GND-Ring. An den anderen drei Löchern hält die Massefläche 3 mm Abstand zur Lochmitte. Auch die Haltelaschen des Potis liegen auf GND: Berührt sein Metall die Front, ist das eine zweite Verbindung. Sie schadet nicht, denn beide führen zu GND.

### G: Sicherung gegen Lautsprecherausgänge

Nicht umgesetzt. Eine selbstrückstellende Sicherung (PTC) oder Schmelzsicherung in den Signalleitungen würde die Dioden schützen, braucht aber Platz und kann das Signal ungleich machen.

### F: Mechanik

Kabel an der Platine mit Kabelbinder oder Heißkleber sichern. Einen Schutzbügel für den Umschalter DRY / WET gibt es bewusst nicht.

## Offene Diskussion: 48 V Phantomspeisung

**Stand V22:** 48 V sind nicht erlaubt. Liegen sie versehentlich an SEND oder OUTPUT an, halten C2 bis C5 sie aus der Box heraus. Ein Kondensatormikrofon an INPUT bekommt deshalb keinen Strom.

Zu entscheiden:

- [ ] **Sollen Kondensatormikrofone gehen?** Wenn nein, bleibt alles wie jetzt.
- [ ] **Falls ja, woher kommen die 48 V?**

| Möglichkeit | Dafür | Dagegen |
|---|---|---|
| Externes Speisegerät zwischen Mikrofon und INPUT | Box bleibt unverändert. Übliche Speisegeräte lassen am Ausgang keine 48 V durch | zusätzliches Gerät und Netzteil. Am konkreten Gerät prüfen, dass am Ausgang keine 48 V anliegen |
| 48 V vom Gerät an OUTPUT oder SEND zum Mikrofon durchleiten | kein zusätzliches Gerät | neue Schaltung und neue Platine. Beim Umschalten darf die Speisung nicht abreißen, und nur ein Gerät darf speisen. Die Speisung ginge auch an Line-Geräte an INPUT |
| Speisung in der Box | unabhängig von anderen Geräten | Box braucht Strom und ist nicht mehr passiv |

- [ ] **Reicht der Schutz bei falscher Verkabelung?** 48 V an INPUT oder RETURN laden C2 bis C5 falsch herum. Bipolare Elkos würden das lösen, siehe B.
- [ ] **Halten R14 bis R17 die Entladung aus?** Das Datenblatt nennt keine Grenze für so kurze Impulse, siehe A. Am ersten Aufbau testen.
- [ ] **Knacken:** Beim Ein- und Ausschalten der 48 V kann es an SEND und OUTPUT laut knacken. Vorher stummschalten.
- [ ] **Aufdruck:** Bleibt „NO 48V“, oder wird er nach der Entscheidung geändert?
