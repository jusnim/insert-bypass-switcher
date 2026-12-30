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
| Kondensatormikrofon mit 48 V | – | – | – | **nein** | nur mit externem 48-V-Speisegerät vor INPUT, siehe [Schutzkonzept](5_Schutzkonzept.md#48-v-phantomspeisung) |
| Endstufen-Ausgang für Lautsprecher ohne eigenen Verstärker | – | – | – | **nein** | kann Box, angeschlossene Geräte und Verstärker beschädigen. Stattdessen den Line- oder DI-Ausgang des Verstärkers nehmen |
| Line-Ausgang, der sonst zu einer Aktivbox führt | ca. 0,3 bis 1,2 V | −34 dB | XLR oder TRS-Klinke | ja | ist kein Endstufen-Ausgang |

## An RETURN

RETURN bekommt den Ausgang der Bearbeitung. Geeignet sind Mikrofon- und Line-Ausgänge, symmetrisch oder unsymmetrisch. Bei Line-Ausgängen mit COARSE −20 dB und FINE ganz links beginnen, siehe [Schaltung](2_Schaltung.md#return-level-coarse-und-fine). **Pedale immer mit COARSE −20 dB** betreiben. **Cinch-Ausgänge und Röhrengeräte** mit −20 dB, wenn OUTPUT an einem Mikrofoneingang hängt. Hängt OUTPUT an einem Line-Eingang, COARSE 0 dB und FINE ganz rechts nehmen, sonst ist WET etwa 14 dB leiser als DRY. Bei COARSE 0 dB und FINE weit links wird RETURN für diese Geräte zu niederohmig, der Ton verliert dann Pegel und Bass.

**Keinen Stereo-Ausgang** (links/rechts, zum Beispiel PC, Kopfhörer oder Stereo-Effekt) mit einem Stereokabel anschließen: Alles, was auf beiden Kanälen gleich ist, löscht sich aus, zum Beispiel Gesang. Einen Adapter nehmen, der beide Kanäle zu Mono mischt oder sie in zwei Stecker trennt, und dann nur einen Kanal anschließen. Einen Mono-Stecker nicht direkt in die Stereo-Buchse stecken, er schließt den rechten Kanal kurz.

**Rückkopplung vermeiden:** Hängen OUTPUT und RETURN am selben Interface oder Mischpult, darf das Signal von OUTPUT nicht auf den Ausgang gelangen, der zu RETURN führt. Sonst pfeift es in WET.

## Pedale

Pedale haben Mono-Klinken und sind unsymmetrisch. Damit es nicht brummt:

1. **Batterie oder isoliertes Netzteil** verwenden. Ohne Masseschleife gibt es keine Störung, das wirkt am stärksten.
2. **Von SEND zum Pedal:** ein Kabel mit Stereoklinke an der Box, deren Ring nicht angeschlossen ist: Spitze auf Spitze, Schaft auf Schaft. Ein normales Mono-Kabel legt Pin 3 auf Masse, dann kann auch DRY brummen (gerechnet bis etwa 800 µV je 1 mV Störung statt unter 1 µV). Mit offenem Ring bekommt das Pedal etwa 6 dB weniger Pegel.
3. **Vom Pedal zu RETURN:** ein normales Mono-Kabel, COARSE auf −20 dB.
4. **Zwischen SEND und Pedal gehört ein Interface oder Vorverstärker**, wenn ein Mikrofon an INPUT hängt oder INPUT auf −34 dB steht: SEND führt dann nur Mikrofonpegel, viel zu leise für ein Pedal. Aufbau siehe unten, Weg A oder B.
5. **Pedal direkt an SEND** geht nur mit Line-Pegel und INPUT 0 dB. DRY ist dann je nach Quelle etwa 13 bis 21 dB lauter als WET, weil RETURN für Pedale auf COARSE −20 dB steht. Das kann nur das Gerät an OUTPUT ausgleichen.

**Warum COARSE −20 dB?** Bei 0 dB verliert ein Pedal Pegel und Bass, siehe [Last an RETURN](2_Schaltung.md#return-level-coarse-und-fine). Außerdem brummt es viel stärker, in jeder Stellung von FINE: Die Mono-Klinke macht die beiden Leitungen ungleich, und nur R1 und R2 (je 10 kΩ) gleichen das weitgehend aus. Gerechnet je 1 mV Störung sind es etwa 280 µV bei 0 dB und 8 µV bei −20 dB.

**Warum der offene Ring?** Eine Mono-Klinke an SEND verbindet Pin 3 mit Masse, dadurch wird auch DRY unsymmetrisch:

| Stecker in SEND (SEND ON) | Brummen in DRY je 1 mV Störung | Pegel am Pedal |
|---|---|---|
| Mono-Klinke, Quelle erdfrei (Mikrofon) | ca. 95 µV | −1 dB |
| Mono-Klinke, Quelle geerdet (Line) | ca. 415 µV, je nach Quelle bis etwa 800 µV, DRY wird außerdem leiser | etwa −3 dB |
| **Stereoklinke, Ring nicht angeschlossen** | **unter 1 µV** | etwa −7 dB |

Der offene Ring schützt nur DRY. Am Eingang des Pedals bleibt die volle Störung, weil er unsymmetrisch ist. Dagegen hilft nur Punkt 1.

**Typische Spannungen:** Mikrofon 1 bis 10 mV, E-Gitarre 0,1 bis 1 V, Pedal 0,1 bis 1 V, Profi-Line 1,2 V. Die 9 V eines Pedals sind nur seine Stromversorgung.

### Mikrofon, Interface und Pedal zusammen

OUTPUT geht hier in einen Mikrofoneingang. Das Interface verstärkt das Mikrofon für das Pedal.

| Weg | Aufbau | Merkmale |
|---|---|---|
| **A: Pedal direkt an RETURN** | SEND → Mikrofoneingang des Interfaces, Line-Ausgang des Interfaces → Pedal → RETURN | wenig Anschlüsse nötig |
| **B: Pedal am Interface** | SEND → Interface → Pedal → Instrumenteneingang (Hi-Z) des Interfaces, dessen Line-Ausgang → RETURN | kräftigerer Ausgang an RETURN, mit symmetrischem Ausgang weniger Brummen, Pegel am Interface regelbar. Braucht einen Ausgang und einen Eingang mehr |

1. INPUT auf 0 dB, SEND auf ON, COARSE auf −20 dB.
2. Den Ausgang des Interfaces zum Pedal leise beginnen und auf etwa 0,1 bis 0,3 V bringen. Voll aufgedreht verzerrt das Pedal ungewollt.
3. Mit FINE angleichen, bis WET so laut ist wie DRY.
4. 48 V an Interface und Mischpult ausgeschaltet lassen, also nur Mikrofone verwenden, die keine 48 V brauchen.
5. Läuft das Signal durch einen Rechner, kommt es verzögert an. Vorher testen, ob das stört.

## An SEND und OUTPUT

**Line-Quelle an INPUT:** SEND und OUTPUT beide an Line-Eingänge (INPUT 0 dB) oder beide an Mikrofoneingänge (INPUT −34 dB). Gemischt ist ein Weg zu leise oder übersteuert.

SEND gibt das Original aus, solange der Schalter SEND auf ON steht, egal ob DRY oder WET gewählt ist. Es kann deshalb auch ohne RETURN benutzt werden, zum Beispiel für eine Aufnahme.

| Ziel | Einstellung | Geht? |
|---|---|---|
| Mikrofoneingang, zum Beispiel an Mischpult oder Interface | INPUT passend zur Quelle, RETURN LEVEL so, dass WET gleich laut ist wie DRY | ja |
| Line-Eingang, Quelle liefert Line-Pegel | INPUT auf 0 dB, das Signal läuft fast ungedämpft durch. RETURN LEVEL so, dass WET gleich laut ist wie DRY | ja, über die Klinkenbuchse |
| Unsymmetrischer Eingang (Cinch, Mono-Klinke) an OUTPUT | – | **nein**, −34 dB und FINE wirken kaum. Line-Übertrager 1:1 (symmetrisch auf unsymmetrisch) dazwischen, keine DI-Box |
| Line-Eingang, Quelle ist ein Mikrofon | – | nein, zu leise |
| Unsymmetrischer Eingang (Cinch, Mono-Klinke) an SEND | – | ja, mit dem Kabel mit offenem Ring wie bei [Pedalen](#pedale). Sonst kann es auch in DRY brummen |
| Stereo-Eingang (links/rechts) von PC, Recorder oder Kamera, an SEND oder OUTPUT | – | **nein**, links und rechts kommen gegenphasig an, in Mono verschwindet der Ton. Line-Übertrager 1:1 dazwischen |
| Kopfhörer | – | nein, braucht einen Verstärker |
