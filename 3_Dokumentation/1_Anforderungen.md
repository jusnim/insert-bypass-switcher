# Einsatz und Anforderungen

Die Box schaltet ein Audiosignal zwischen Original (INPUT) und bearbeitetem Signal (RETURN) um. Das Original lässt sich dabei die ganze Zeit über SEND ausgeben, egal ob gerade DRY oder WET gewählt ist. Sie arbeitet passiv, ohne Strom. Pro Mono-Kanal wird eine Box gebaut.

## Motivation

Ursprünglich war die Box für Mikrofone gedacht: Das Mikrofonsignal sollte extern bearbeitet werden, zum Beispiel am Computer, und sich trotzdem jederzeit sofort auf das unbearbeitete Original zurückschalten lassen. Dieser Fall bestimmt die empfindlichsten Stellen der Schaltung, etwa Goldkontakte, symmetrische Leitungen und den Umgang mit Phantomspeisung.

Benutzen lässt sie sich allgemeiner, als Insert mit Bypass für jede Mikrofon- oder Line-Quelle:

| Anschluss | Woran er hängt | Beispiele |
|---|---|---|
| INPUT | Quelle | Mikrofon, Keyboard, Mischpult-Ausgang |
| SEND | Eingang der Bearbeitung | Effektgerät, Kompressor, Audio-Interface; auch Aufnahmegerät ohne Rückweg |
| RETURN | Ausgang der Bearbeitung | dasselbe Gerät |
| OUTPUT | Ziel | Mischpult, Vorverstärker, Aktivbox mit passendem Eingang |

Welche Geräte genau passen, steht unter [Geräte](3_Geraete.md).

## Annahmen

| Nr. | Annahme | Wert oder Begründung | Status |
|---|---|---|---|
| A1 | Keine Quelle braucht Phantomspeisung | +48 V bleibt an allen angeschlossenen Geräten aus, Mikrofone sind also dynamisch oder haben ein eigenes Speisegerät | entschieden |
| A2 | Die Bearbeitung hat pro Kanal einen Eingang und einen Ausgang | einer für SEND, einer für RETURN | angenommen |
| A3 | Verzögerung der Bearbeitung bleibt unter etwa 10 ms | nur bei digitaler Bearbeitung wichtig, ab etwa 20 ms stört sie | hängt vom angeschlossenen Gerät ab, wird für die Box nicht getestet |
| A4 | Mikrofonpegel | 1 bis 10 mV, gerechnet mit 3 mV | angenommen |
| A5 | Ausgangspegel der Bearbeitung (RETURN) | meist Line-Pegel, 0,3 bis 1,2 V, gerechnet mit 300 mV. COARSE und FINE senken ihn auf den Pegel von INPUT ab. Mikrofonpegel geht auch: COARSE 0 dB und FINE ganz rechts lassen ihn mit etwa 2,6 dB Verlust durch | angenommen |
| A6 | Eingangswiderstand eines Mikrofoneingangs | ca. 3 kΩ | angenommen |
| A7 | Massestörung | ca. 1 mV bei 0,1 Ω Schirmwiderstand; bei einem Gerät ohne Schutzleiter ca. 115 V über 4,4 nF | angenommen |

## Anforderungen

Alle elf Anforderungen sind in V22 gezeichnet und gerechnet. Bestätigt sind sie erst, wenn ein Kanal gebaut und gemessen ist.

| Nr. | Anforderung | Umsetzung |
|---|---|---|
| R1 | Pro Kanal zwischen Original und Bearbeitung umschalten | SW1 (DRY / WET), zweipolig: schaltet Pin 2 und Pin 3 gemeinsam |
| R2 | Original funktioniert auch, wenn die Bearbeitung ausfällt oder aus ist | in Stellung DRY liegen nur Schalter, Widerstände und Kondensatoren im Weg, kein Strom nötig |
| R3 | Original lässt sich die ganze Zeit ausgeben | SEND wird vor dem Umschalter SW1 abgegriffen und ist unabhängig von DRY und WET |
| R4 | SEND lässt sich abschalten | SW3 legt Pin 2 und 3 von SEND auf Masse, der angeschlossene Eingang bleibt ruhig |
| R5 | INPUT und RETURN gleich laut, ohne Software-Regler | FINE stufenlos von −3 bis etwa −37 dB, COARSE senkt um weitere 20 dB ab |
| R6 | Auch Geräte mit Mikrofonpegel an RETURN | COARSE 0 dB und FINE ganz rechts: etwa 2,6 dB Verlust |
| R7 | Brummunterdrückung der symmetrischen Leitung erhalten | gleiche Bauteile auf Pin 2 und 3: Widerstände mit 1 % (R1 und R2 mit 0,1 %), Elkos nachgemessen und höchstens 4 % auseinander. FINE liegt quer zwischen beiden Leitungen und stört das Gleichgewicht nicht, siehe [Schaltung](2_Schaltung.md#fine-und-brummen) |
| R8 | Kein Brummen durch Masseschleifen: Sind die Geräte an SEND/RETURN und an INPUT/OUTPUT auch über das Stromnetz verbunden, darf über die Kabelschirme kaum Strom fließen. Das soll ohne Schalter funktionieren, den man falsch stellen kann | Die Massen beider Seiten sind getrennt und nur über den Ground Loop Breaker verbunden: 100 Ω bremsen den Brummstrom auf etwa ein Tausendstel, 10 nF leiten Funkstörungen ab, Dioden begrenzen die Spannung bei einem Fehler auf etwa 1,2 V. Siehe [Schaltung](2_Schaltung.md#masse-ground-loop-breaker) |
| R9 | Kanäle einzeln baubar und nebeneinander stellbar | eine Platine und ein Gehäuse pro Kanal, 60 mm breit |
| R10 | Bei JLCPCB bestellbar | Gerber, Stückliste und Bestückungsdatei; auch Schalter und Poti. Nur die Buchsen von Hand |
| R11 | Mikrofone und Line-Geräte am INPUT | SW5 mit 0 dB und −34 dB (LINE → MIC) |

## Bekannte Grenzen

- In Stellung WET mit SEND OFF kommt kein Ton, weil die Bearbeitung dann kein Signal erhält.
- Bei SEND ON hängt die Quelle an zwei Eingängen und wird etwas leiser, bei Mikrofonen etwa 0,4 bis 1,3 dB, bei Mikrofonen mit 300 bis 600 Ω bis etwa 2,4 dB.
- WET ist auch bei FINE ganz rechts etwa 1,5 dB leiser als DRY. Ausgleich am Ausgangsregler des Geräts an RETURN.
- Die Box kann nur durchleiten und leiser machen, nicht verstärken.
- Es gibt keine Pegelanzeige. INPUT und RETURN werden nach Gehör angeglichen oder mit der Pegelanzeige des Geräts an OUTPUT: zwischen DRY und WET umschalten und FINE drehen, bis beide gleich hoch ausschlagen. Eine passive Anzeige in der Box ist nicht sinnvoll: Mikrofonsignale (wenige mV) sind viel zu schwach für Zeiger oder LED. Bei Line-Pegel ginge ein Zeigerinstrument (VU-Meter), es würde das Signal aber belasten und leicht verzerren.
- Der Ground Loop Breaker trennt SEND/RETURN von INPUT/OUTPUT. Hängen an INPUT ein geerdetes Gerät mit unsymmetrischem Ausgang (PC, Keyboard) und an OUTPUT ein geerdetes Mischpult, kann es zwischen diesen beiden brummen. Auch Cinch-Geräte an RETURN brummen bei COARSE 0 dB stärker (am Line-Eingang gerechnet etwa 100 bis 160 µV je 1 mV Störung). Abhilfe: Line-Übertrager am unsymmetrischen Gerät.
- Ein Gerät mit Netzteil ohne Schutzleiter, zum Beispiel ein Laptop, kann trotz Ground Loop Breaker brummen. Nur Übertrager trennen vollständig.
