# Einsatz und Anforderungen

Was die Box macht, steht in der [README](../README.md). Hier steht, wofür sie gedacht ist und was sie können muss.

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
| A1 | Keine Quelle braucht Phantomspeisung | siehe [Schutzkonzept](5_Schutzkonzept.md#48-v-phantomspeisung) | entschieden |
| A2 | Die Bearbeitung hat pro Kanal einen Eingang und einen Ausgang | einer für SEND, einer für RETURN | angenommen |
| A3 | Verzögerung der Bearbeitung bleibt unter etwa 10 ms | nur bei digitaler Bearbeitung wichtig, ab etwa 20 ms stört sie | hängt vom angeschlossenen Gerät ab, wird für die Box nicht getestet |
| A4 | Mikrofonpegel | gerechnet mit 3 mV, Bereich siehe [Geräte](3_Geraete.md#an-input) | angenommen |
| A5 | Ausgangspegel der Bearbeitung (RETURN) | meist Line-Pegel, gerechnet mit 300 mV | angenommen |
| A6 | Eingangswiderstand eines Mikrofoneingangs | ca. 3 kΩ, Geräte haben meist 1,5 bis 3 kΩ | angenommen |
| A7 | Massestörung | ca. 1 mV bei 0,1 Ω Schirmwiderstand; bei einem Gerät ohne Schutzleiter ca. 115 V über 4,4 nF | angenommen |
| A8 | Innenwiderstand der Quelle an INPUT und RETURN | 150 Ω, typisch für ein dynamisches Mikrofon. Andere Geräte (30 Ω bis 10 kΩ) rechnet der [Szenarientest](../5_Tests/Ergebnisse/ergebnis_szenarien.md) durch | angenommen |
| A9 | Regelkurve des Potis FINE | aus dem Diagramm im Datenblatt des Herstellers abgelesen, das einzelne Poti kann abweichen | Datenblatt |

## Anforderungen

R1 bis R11 sind gezeichnet und gerechnet, R12 ist nur teilweise erfüllt. Bestätigt sind sie erst, wenn ein Kanal gebaut und gemessen ist.

| Nr. | Anforderung | Umsetzung |
|---|---|---|
| R1 | Pro Kanal zwischen Original und Bearbeitung umschalten | SW1 (DRY / WET), zweipolig: schaltet Pin 2 und Pin 3 gemeinsam |
| R2 | Original funktioniert auch, wenn die Bearbeitung ausfällt oder aus ist | in Stellung DRY liegen nur Schalter, Widerstände und Kondensatoren im Weg, kein Strom nötig |
| R3 | Original lässt sich die ganze Zeit ausgeben | SEND wird vor dem Umschalter SW1 abgegriffen und ist unabhängig von DRY und WET |
| R4 | SEND lässt sich abschalten | SW3 legt Pin 2 und 3 von SEND auf Masse, der angeschlossene Eingang bleibt ruhig |
| R5 | INPUT und RETURN gleich laut, ohne Software-Regler | COARSE und FINE, siehe [Pegel](8_Pegel.md#return-level-coarse-und-fine) |
| R6 | Auch Geräte mit Mikrofonpegel an RETURN | COARSE 0 dB und FINE ganz rechts |
| R7 | Brummunterdrückung der symmetrischen Leitung erhalten | gleiche Bauteile auf Pin 2 und 3, FINE quer dazwischen, siehe [Brummen](9_Brummen.md#fine-und-brummen) |
| R8 | Kein Brummen durch Masseschleifen: Sind die Geräte an SEND/RETURN und an INPUT/OUTPUT auch über das Stromnetz verbunden, darf über die Kabelschirme kaum Strom fließen. Das soll ohne Schalter funktionieren, den man falsch stellen kann | getrennte Massen, siehe [Ground Loop Breaker](9_Brummen.md#masse-ground-loop-breaker) |
| R9 | Kanäle einzeln baubar und nebeneinander stellbar | eine Platine und ein Gehäuse pro Kanal |
| R10 | Bei JLCPCB bestellbar | fertige Dateien, siehe [Bestellung](../1_Bestellung/README.md#platine-bei-jlcpcb) |
| R11 | Mikrofone und Line-Geräte am INPUT | SW5 (INPUT) |
| R12 | So wenig selbst löten wie möglich | JLCPCB lötet alle Bauteile der Platine, auch Schalter und Poti. Von Hand bleiben die Kabel zu den Buchsen: 36 Lötstellen, 12 an der Platine und 24 an den Buchsen. Wie es weniger werden könnte, steht unter [Alternativen](6_Alternativen.md#weniger-löten) |

## Bekannte Grenzen

- Die Box kann nur durchleiten und leiser machen, nicht verstärken.
- Es gibt keine Pegelanzeige. INPUT und RETURN werden nach Gehör angeglichen oder mit der Pegelanzeige des Geräts an OUTPUT: zwischen DRY und WET umschalten und FINE drehen, bis beide gleich hoch ausschlagen. Eine passive Anzeige in der Box ist nicht sinnvoll: Mikrofonsignale (wenige mV) sind viel zu schwach für Zeiger oder LED. Bei Line-Pegel ginge ein Zeigerinstrument (VU-Meter), es würde das Signal aber belasten und leicht verzerren.
- Einige Pegelunterschiede lassen sich nicht ausgleichen, siehe [Pegel](8_Pegel.md#was-sich-nicht-ausgleichen-lässt). In manchen Aufbauten kann es trotzdem brummen, siehe [Brummen](9_Brummen.md#was-trotzdem-brummen-kann).
