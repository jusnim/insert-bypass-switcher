# Setup und Anforderungen

Die Box schaltet ein Mikrofon zwischen Original (INPUT) und bearbeitetem Signal (RETURN) um und gibt das Original gleichzeitig an den PC weiter. Sie arbeitet passiv, ohne Strom, und wird pro Mikrofon einmal gebaut.

**Größtes Risiko:** Ob die Bearbeitung am PC ohne störende Verzögerung läuft, ist noch nicht getestet.

## Setup und Annahmen

Bis zu vier Mikrofone laufen über je eine Box zum Mischpult Yamaha MG12. Der PC bekommt das Original und liefert das bearbeitete Signal zurück.

| Nr. | Annahme | Wert oder Begründung | Status |
|---|---|---|---|
| A1 | Mischpult ist ein Yamaha MG12 | hat kein USB, deshalb ein externes Interface | bekannt |
| A2 | Zwei Hauptlautsprecher und ein Nebenraum | STEREO OUT und GROUP OUT 1 | bekannt |
| A3 | Mikrofone sind dynamisch | +48 V bleibt an MG12 und Interface aus | angenommen |
| A4 | Interface hat 4 Mikrofoneingänge und 4 Ausgänge | Behringer UMC404HD vorgesehen | angenommen |
| A5 | Verzögerung über den PC bleibt unter etwa 10 ms | ab etwa 20 ms stört sie | **zu prüfen** |
| A6 | Mikrofonpegel | 2 bis 10 mV, gerechnet mit 3 mV | angenommen |
| A7 | Ausgangspegel des Interface | 0,3 bis 1,2 V, gerechnet mit 300 mV | angenommen |
| A8 | Eingangswiderstand des MG12 | ca. 3 kΩ | angenommen |
| A9 | Massestörung | ca. 1 mV bei 0,1 Ω Schirmwiderstand; ohne Schutzleiter ca. 115 V über 4,4 nF | angenommen |

## Anforderungen

Alle elf Anforderungen sind in V21 gezeichnet und gerechnet. Bestätigt sind sie erst, wenn ein Kanal gebaut und gemessen ist.

| Nr. | Anforderung | Umsetzung |
|---|---|---|
| R1 | Pro Mikrofon zwischen Original und Bearbeitung umschalten | SW1 (DRY / WET), zweipolig: schaltet Pin 2 und Pin 3 gemeinsam |
| R2 | Original funktioniert auch bei ausgeschaltetem PC | in Stellung DRY liegen nur Schalter, Widerstände und Kondensatoren im Weg, kein Strom nötig |
| R3 | PC bekommt immer das unbearbeitete Original | SEND wird vor dem Umschalter SW1 abgegriffen |
| R4 | SEND lässt sich abschalten | SW3 legt Pin 2 und 3 von SEND auf Masse, der Eingang am Interface bleibt ruhig |
| R5 | INPUT und RETURN gleich laut, ohne Software-Regler | FINE stufenlos von 0 bis −40 dB, COARSE senkt um weitere 20 dB ab |
| R6 | Auch Geräte mit Mikrofonpegel an RETURN | COARSE 0 dB und FINE ganz rechts: nur etwa 0,7 dB Verlust |
| R7 | Brummunterdrückung der symmetrischen Leitung erhalten | gleiche Bauteile auf Pin 2 und 3, Widerstände mit 1 %. Ausnahme ist das Doppelpoti FINE, siehe [Schaltung](2_Schaltung.md#fine-und-brummen) |
| R8 | Masseschleife begrenzen, ohne Schalter | Ground Loop Breaker statt Ground-Lift-Schalter |
| R9 | Kanäle einzeln baubar und nebeneinander stellbar | eine Platine und ein Gehäuse pro Kanal, 60 mm breit |
| R10 | Bei JLCPCB bestellbar | Gerber, Stückliste und Bestückungsdatei; Poti, Schalter und Buchsen von Hand |
| R11 | Auch andere Geräte als Mikrofone am INPUT | SW5 mit 0 dB und −34 dB (LINE → MIC) |

## Bekannte Grenzen

- In Stellung WET mit SEND OFF kommt kein Ton, weil das Interface dann kein Signal erhält.
- Bei SEND ON hängt das Mikrofon an zwei Eingängen und wird etwa 0,4 bis 1,3 dB leiser, je nach Mikrofon und Eingängen.
- Die Box kann nur durchleiten und leiser machen, nicht verstärken.
- Es gibt keine Pegelanzeige. INPUT und RETURN werden nach Gehör angeglichen.
- Ein Laptop am Netzteil kann trotz Ground Loop Breaker brummen. Nur Übertrager trennen vollständig.
