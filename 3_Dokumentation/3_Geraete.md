# Welche Geräte passen

Die Pegel sind typische Werte.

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
| PC, Handy, Kopfhörerausgang | ca. 0,3 V, je nach Lautstärke | −34 dB | Adapter, der Stereo zu Mono mischt | ja | siehe [Stereo-Ausgänge](#stereo-ausgänge) |
| Aktiver Bass, Gitarre mit Vorverstärker, Pedal | ca. 0,1 bis 1 V | −34 dB | Mono-Klinke (TS) | meistens | der Ausgang muss niederohmig sein, INPUT hat bei −34 dB ca. 10 kΩ |
| Passive E-Gitarre, passiver E-Bass | ca. 0,1 bis 1 V | 0 dB | Klinke in DI-Box, dann XLR | nur mit DI-Box | direkt eingesteckt klingt sie dumpf und leise. Die DI-Box darf keine Phantomspeisung brauchen |
| Kondensatormikrofon mit 48 V | – | – | – | **nein** | nur mit externem 48-V-Speisegerät vor INPUT, siehe [Schutzkonzept](5_Schutzkonzept.md#48-v-phantomspeisung) |
| Endstufen-Ausgang für Lautsprecher ohne eigenen Verstärker | – | – | – | **nein** | kann Box, angeschlossene Geräte und Verstärker beschädigen. Stattdessen den Line- oder DI-Ausgang des Verstärkers nehmen |
| Line-Ausgang, der sonst zu einer Aktivbox führt | ca. 0,3 bis 1,2 V | −34 dB | XLR oder TRS-Klinke | ja | ist kein Endstufen-Ausgang |

## An RETURN

RETURN bekommt den Ausgang der Bearbeitung. Geeignet sind Mikrofon- und Line-Ausgänge, symmetrisch oder unsymmetrisch. So stehen COARSE und FINE, danach [angleichen](8_Pegel.md#wet-so-laut-machen-wie-dry):

- **Interface, Mischpult, Studiogerät:** Line-Geräte mit −20 dB, wenn OUTPUT an einem Mikrofoneingang hängt. An einem Line-Eingang COARSE 0 dB und FINE weit rechts.
- **Cinch-Ausgänge und Röhrengeräte** mit −20 dB, wenn OUTPUT an einem Mikrofoneingang hängt. Hängt OUTPUT an einem Line-Eingang, COARSE 0 dB und FINE ganz rechts nehmen, sonst ist WET etwa 14 dB leiser als DRY.
- **Pedale immer mit COARSE −20 dB** betreiben, siehe [Pedale](#pedale).
- **Geräte mit Mikrofonpegel** mit COARSE 0 dB und FINE weit rechts.

Bei COARSE 0 dB und FINE weit links kann RETURN für manche Geräte zu niederohmig sein, siehe [Last an RETURN](8_Pegel.md#last-an-return).

**Rückkopplung vermeiden:** Hängen OUTPUT und RETURN am selben Interface oder Mischpult, darf das Signal von OUTPUT nicht auf den Ausgang gelangen, der zu RETURN führt. Sonst pfeift es in WET.

## Stereo-Ausgänge

**Keinen Stereo-Ausgang** (links/rechts, zum Beispiel PC, Kopfhörer oder Stereo-Effekt) mit einem Stereokabel an INPUT oder RETURN anschließen: Alles, was auf beiden Kanälen gleich ist, löscht sich aus, zum Beispiel Gesang. Einen Adapter nehmen, der beide Kanäle zu Mono mischt oder sie in zwei Stecker trennt, und dann nur einen Kanal anschließen. Einen Mono-Stecker nicht direkt in die Stereo-Buchse stecken, er schließt den rechten Kanal kurz.

## Pedale

Pedale haben Mono-Klinken und sind unsymmetrisch. Damit es nicht brummt:

1. **Batterie oder isoliertes Netzteil** verwenden. Ohne Masseschleife gibt es keine Störung, das wirkt am stärksten.
2. **Von SEND zum Pedal:** ein Kabel mit Stereoklinke an der Box, deren Ring nicht angeschlossen ist: Spitze auf Spitze, Schaft auf Schaft. Ein normales Mono-Kabel legt Pin 3 auf Masse, dann kann auch DRY brummen, siehe Tabelle unten.
3. **Vom Pedal zu RETURN:** ein normales Mono-Kabel, COARSE auf −20 dB.
4. **Zwischen SEND und Pedal gehört ein Interface oder Vorverstärker**, wenn ein Mikrofon an INPUT hängt oder INPUT auf −34 dB steht: SEND führt dann nur Mikrofonpegel, viel zu leise für ein Pedal. Aufbau siehe unten, Weg A oder B.
5. **Pedal direkt an SEND** geht nur mit Line-Pegel und INPUT 0 dB. DRY ist dann je nach Quelle etwa 13 bis 21 dB lauter als WET, weil RETURN für Pedale auf COARSE −20 dB steht. Das kann nur das Gerät an OUTPUT ausgleichen.

**Warum COARSE −20 dB?** Bei 0 dB verliert ein Pedal Pegel und Bass, siehe [Last an RETURN](8_Pegel.md#last-an-return). Außerdem brummt es viel stärker, in jeder Stellung von FINE: Die Mono-Klinke macht die beiden Leitungen ungleich, und nur R1 und R2 (je 10 kΩ) gleichen das weitgehend aus. Die Werte stehen unter [Brummen](9_Brummen.md#fine-und-brummen).

**Warum der offene Ring?** Eine Mono-Klinke an SEND verbindet Pin 3 mit Masse, dadurch wird auch DRY unsymmetrisch:

| Stecker in SEND (SEND ON) | Brummen in DRY je 1 mV Störung | Pegel am Pedal |
|---|---|---|
| Mono-Klinke, Quelle erdfrei (Mikrofon) | ca. 95 µV | −1 dB |
| Mono-Klinke, Quelle geerdet (Line) | ca. 415 µV, je nach Quelle bis etwa 800 µV, DRY wird außerdem leiser | etwa −3 dB |
| **Stereoklinke, Ring nicht angeschlossen** | **unter 1 µV** | etwa −7 dB |

Der offene Ring schützt nur DRY. Am Eingang des Pedals bleibt die volle Störung, weil er unsymmetrisch ist. Dagegen hilft nur Punkt 1.

Die 9 V eines Pedals sind nur seine Stromversorgung.

### Mikrofon, Interface und Pedal zusammen

OUTPUT geht hier in einen Mikrofoneingang. Das Interface verstärkt das Mikrofon für das Pedal.

| Weg | Aufbau | Merkmale |
|---|---|---|
| **A: Pedal direkt an RETURN** | SEND → Mikrofoneingang des Interfaces, Line-Ausgang des Interfaces → Pedal → RETURN | wenig Anschlüsse nötig |
| **B: Pedal am Interface** | SEND → Interface → Pedal → Instrumenteneingang (Hi-Z) des Interfaces, dessen Line-Ausgang → RETURN | kräftigerer Ausgang an RETURN, mit symmetrischem Ausgang weniger Brummen, Pegel am Interface regelbar. Braucht einen Ausgang und einen Eingang mehr |

1. INPUT auf 0 dB, SEND auf ON, COARSE auf −20 dB.
2. Den Ausgang des Interfaces zum Pedal leise beginnen und auf etwa 0,1 bis 0,3 V bringen. Voll aufgedreht verzerrt das Pedal ungewollt.
3. Mit FINE angleichen, bis WET so laut ist wie DRY.
4. Läuft das Signal durch einen Rechner, kommt es verzögert an. Vorher testen, ob das stört.

## An SEND und OUTPUT

**Line-Quelle an INPUT:** SEND und OUTPUT beide an Line-Eingänge (INPUT 0 dB) oder beide an Mikrofoneingänge (INPUT −34 dB). Gemischt ist ein Weg zu leise oder übersteuert.

SEND kann auch ohne RETURN benutzt werden, zum Beispiel für eine Aufnahme.

| Ziel | Einstellung | Geht? |
|---|---|---|
| Mikrofoneingang, zum Beispiel an Mischpult oder Interface | INPUT passend zur Quelle, RETURN LEVEL so, dass WET gleich laut ist wie DRY | ja |
| Line-Eingang, Quelle liefert Line-Pegel | INPUT auf 0 dB, das Signal läuft fast ungedämpft durch. RETURN LEVEL so, dass WET gleich laut ist wie DRY | ja, über die Klinkenbuchse |
| Unsymmetrischer Eingang (Cinch, Mono-Klinke) an OUTPUT | – | **nein**, siehe [Eine oder zwei Tonleitungen](#eine-oder-zwei-tonleitungen). Line-Übertrager 1:1 (symmetrisch auf unsymmetrisch) dazwischen, keine DI-Box |
| Line-Eingang, Quelle ist ein Mikrofon | – | nein, zu leise |
| Unsymmetrischer Eingang (Cinch, Mono-Klinke) an SEND | – | ja, mit dem Kabel mit offenem Ring wie bei [Pedalen](#pedale). Sonst kann es auch in DRY brummen |
| Stereo-Eingang (links/rechts) von PC, Recorder oder Kamera, an SEND oder OUTPUT | – | **nein**, links und rechts kommen gegenphasig an, in Mono verschwindet der Ton. Line-Übertrager 1:1 dazwischen |
| Kopfhörer | – | nein, braucht einen Verstärker |

### Eine oder zwei Tonleitungen

| Eingang | Leitungen | Beispiele |
|---|---|---|
| symmetrisch (balanced) | **zwei** für den Ton, dazu Masse | XLR, viele Klinkeneingänge an Mischpult und Interface |
| unsymmetrisch (unbalanced) | **eine** für den Ton, dazu Masse | Cinch, Mono-Klinke, Gitarreneingang |

Die Box braucht an OUTPUT einen Eingang mit zwei Tonleitungen:

- **Leiser machen:** INPUT −34 dB und FINE verkleinern den Unterschied zwischen den beiden Leitungen. Ein Eingang mit nur einer Leitung hört diesen Unterschied nicht und bleibt deshalb fast gleich laut.
- **Brummen:** Es trifft beide Leitungen gleich und hebt sich nur auf, wenn der Eingang beide vergleicht.

**Achtung Insert-Buchse:** Sie sieht aus wie eine Stereoklinke. Ihre zwei Kontakte sind aber ein Ausgang und ein Eingang mit je nur einer Tonleitung.
