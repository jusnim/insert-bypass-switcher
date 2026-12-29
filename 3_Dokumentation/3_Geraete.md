# Welche Geräte passen

Die Box bleibt passiv: Sie kann Signale durchleiten und leiser machen, aber nicht verstärken. Die Pegel sind typische Werte, gemessen ist noch nichts.

> **Faustregel für den Schalter INPUT:** Er steht auf **0 dB**, wenn Quelle und Ziel zusammenpassen (Mikrofon → Mikrofoneingang, Line → Line-Eingang). **−34 dB** ist nur für ein Line-Gerät, das an einem Mikrofoneingang ankommen soll.

## An INPUT

INPUT ist eine Kombibuchse für XLR und 6,3-mm-Klinke. TRS-Klinke hat drei Kontakte und überträgt ein symmetrisches Mono-Signal. TS-Klinke hat zwei Kontakte und ist unsymmetrisch.

Die Spalte „INPUT“ gilt für Mikrofoneingänge an OUTPUT und SEND. Bei Line-Eingängen immer 0 dB nehmen.

| Gerät | Typischer Pegel | INPUT | Anschluss | Geht? | Beachten |
|---|---|---|---|---|---|
| Dynamisches Mikrofon | 1 bis 10 mV | 0 dB | XLR | ja | – |
| Funkmikrofon-Empfänger | Mikrofon oder Line | je nach Ausgang | XLR oder Klinke | ja | Pegel am Empfänger nachsehen |
| Mischpult, Interface, Studiogerät (Profi-Line, +4 dBu) | ca. 1,2 V | −34 dB | XLR oder TRS-Klinke | ja | ein Kanal pro Box, Stereo braucht zwei |
| Keyboard (Consumer-Line, −10 dBV) | ca. 0,3 V | −34 dB | Mono-Klinke (TS) | ja | Mono-Ausgang nehmen, Kabel kurz halten |
| HiFi-Gerät mit Cinch | ca. 0,3 V | −34 dB | Cinch auf Mono-Klinke (TS) | ja | pro Box nur links oder rechts, Kabel kurz halten |
| PC, Handy, Kopfhörerausgang | ca. 0,3 V, je nach Lautstärke | −34 dB | Adapter, der Stereo zu Mono mischt | ja | kein Stereokabel direkt einstecken, sonst verschwinden mittige Signale wie Gesang |
| Aktiver Bass, Gitarre mit Vorverstärker, Pedal | ca. 0,1 bis 1 V | −34 dB | Mono-Klinke (TS) | meistens | der Ausgang muss niederohmig sein, INPUT hat bei −34 dB ca. 10 kΩ |
| Passive E-Gitarre, passiver E-Bass | ca. 0,1 bis 1 V | 0 dB | Klinke in DI-Box, dann XLR | nur mit DI-Box | direkt eingesteckt klingt sie dumpf und leise. Die DI-Box darf keine Phantomspeisung brauchen |
| Kondensatormikrofon mit 48 V | – | – | – | **nein** | Phantomspeisung ist nicht erlaubt |
| Endstufen-Ausgang für Lautsprecher ohne eigenen Verstärker | – | – | – | **nein** | kann Box, angeschlossene Geräte und Verstärker beschädigen. Stattdessen den Line- oder DI-Ausgang des Verstärkers nehmen |
| Line-Ausgang, der sonst zu einer Aktivbox führt | ca. 0,3 bis 1,2 V | −34 dB | XLR oder TRS-Klinke | ja | ist kein Endstufen-Ausgang |

## An RETURN

RETURN bekommt den Ausgang der Bearbeitung. Geeignet sind Mikrofon- und Line-Ausgänge, symmetrisch oder unsymmetrisch. Bei Line-Ausgängen mit COARSE −20 dB und FINE ganz links beginnen, siehe [Schaltung](2_Schaltung.md#return-level-coarse-und-fine). Pedale, Cinch-Ausgänge und Röhrengeräte immer mit COARSE −20 dB betreiben: Bei COARSE 0 dB und FINE weit links wird RETURN für sie zu niederohmig, der Ton verliert dann Pegel und Bass.

## Pedale

Pedale haben Mono-Klinken und sind unsymmetrisch. Damit es nicht brummt:

1. **Batterie oder isoliertes Netzteil** verwenden. Ohne Masseschleife gibt es keine Störung, das wirkt am stärksten.
2. **Von SEND zum Pedal:** ein Kabel mit Stereoklinke an der Box, deren Ring nicht angeschlossen ist: Spitze auf Spitze, Schaft auf Schaft. Ein normales Mono-Kabel legt Pin 3 auf Masse, dann kann auch DRY brummen (gerechnet 95 bis 415 µV je 1 mV Störung statt unter 1 µV). Mit offenem Ring bekommt das Pedal etwa 6 dB weniger Pegel.
3. **Vom Pedal zu RETURN:** ein normales Mono-Kabel, COARSE auf −20 dB.
4. **Quelle:** Line-Pegel passt gut. Mikrofone sind für Pedale zu leise und rauschen dann deutlich, davor gehört ein Vorverstärker.

## An SEND und OUTPUT

SEND gibt das Original aus, solange der Schalter SEND auf ON steht, egal ob DRY oder WET gewählt ist. Es kann deshalb auch ohne RETURN benutzt werden, zum Beispiel für eine Aufnahme.

| Ziel | Einstellung | Geht? |
|---|---|---|
| Mikrofoneingang, zum Beispiel an Mischpult oder Interface | INPUT passend zur Quelle, RETURN LEVEL so, dass WET gleich laut ist wie DRY | ja |
| Line-Eingang, Quelle liefert Line-Pegel | INPUT auf 0 dB, das Signal läuft fast ungedämpft durch. RETURN LEVEL so, dass WET gleich laut ist wie DRY | ja, über die Klinkenbuchse |
| Line-Eingang, Quelle ist ein Mikrofon | – | nein, zu leise |
| Kopfhörer | – | nein, braucht einen Verstärker |
