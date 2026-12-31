# Insert Bypass Switcher

Diese passive Box schaltet ein Audiosignal zwischen Original (INPUT) und bearbeitetem Signal (RETURN) um. Das Original lässt sich dabei die ganze Zeit über SEND ausgeben, egal ob gerade DRY oder WET gewählt ist. Sie braucht keinen Strom. Pro Mono-Kanal wird eine Box gebaut.

Entstanden ist sie für Mikrofone, sie funktioniert aber auch mit Line-Geräten wie Keyboards, Effektgeräten und Mischpulten.

<p>
  <img src="4_Bilder/box_oben.png" alt="3D-Modell der fertigen Box, leicht von oben" width="49%">
  <img src="4_Bilder/box_unten.png" alt="3D-Modell der fertigen Box, leicht von unten" width="49%">
</p>

## Größe

| Teil | Breite × Höhe × Tiefe |
|---|---|
| Gehäuse | 96 × 70 × 62 mm, ohne Knopf, Hebel und Buchsen |
| Schalterplatine (vorne) | 90 × 64 mm, 1,6 mm dick |
| Buchsenplatine (dahinter) | 90 × 64 mm, 1,6 mm dick |

## Signalweg

```mermaid
flowchart LR
    Quelle["Quelle<br/>Mikrofon oder Line"] -->|INPUT| Box[Insert Bypass Switcher]
    Box -->|OUTPUT| Ziel["Ziel<br/>z. B. Mischpult"]
    Box -->|"SEND: Original"| FX["Externe Bearbeitung<br/>z. B. Effektgerät oder Interface"]
    FX -->|"RETURN: bearbeitet"| Box
```

## Bedienung

| Element | Stellung | Aufgabe |
|---|---|---|
| **INPUT** (SW5) | 0 dB | Signal geht unverändert durch |
| | −34 dB LINE → MIC | macht ein Line-Gerät an INPUT leise genug für Mikrofoneingänge an OUTPUT und SEND |
| **Umschalter** (SW1) | DRY | OUTPUT bekommt das Original von INPUT |
| | WET | OUTPUT bekommt das bearbeitete Signal von RETURN |
| **SEND** (SW3) | ON | gibt das Original dauerhaft aus, bei DRY und WET |
| | OFF | SEND ist stumm |
| **RETURN LEVEL COARSE** (SW4) | 0 dB | RETURN wird nicht zusätzlich gesenkt |
| | −20 dB | senkt RETURN um etwa 20 dB |
| **RETURN LEVEL FINE** (RV1) | rechts | −3 dB, lauteste Stellung |
| | links | etwa −37 dB, dazwischen stufenlos, immer zusätzlich zu COARSE |

Welche Stellung zu welchem Gerät passt, steht unter [Geräte](3_Dokumentation/3_Geraete.md).

## Wichtig

Die wichtigsten Regeln stehen auch auf der Box: Warnungen an den Buchsen und eine Kurzanleitung auf der rechten Seite.

### Damit nichts kaputtgeht

| Nicht machen | Stattdessen | Sonst |
|---|---|---|
| Phantomspeisung an einem angeschlossenen Mischpult oder Interface einschalten. Der Schalter gilt oft für mehrere Kanäle | Kondensatormikrofone mit [externem Speisegerät](3_Dokumentation/5_Schutzkonzept.md#48-v-phantomspeisung) vor INPUT | **48 V beschädigen Geräte** |
| Wenn 48 V anliegen könnten: an SEND oder OUTPUT XLR und Klinke gleichzeitig benutzen | Jeweils nur eine Buchse benutzen | **48 V wandern weiter** zum Gerät an der anderen Buchse und können es beschädigen. Beide Buchsen sind direkt verbunden |
| Endstufen-Ausgänge an INPUT oder RETURN anschließen (NO POWER AMP OUTPUTS), also Ausgänge für passive Lautsprecher | Line-Ausgänge, auch solche für Aktivboxen | **Dioden brennen durch** |
| Den Schutzleiter am Netzstecker abkleben oder abtrennen, auch nicht gegen Brummen | Schutzleiter immer angeschlossen lassen | **Stromschlag** |

### Damit der Ton stimmt

| Nicht machen | Stattdessen | Sonst |
|---|---|---|
| An INPUT oder RETURN einen Stereo-Ausgang (links/rechts, zum Beispiel PC oder Handy) mit Stereokabel anschließen | Adapter, der zu Mono mischt, oder nur einen Kanal, siehe [Stereo-Ausgänge](3_Dokumentation/3_Geraete.md#stereo-ausgänge) | **Alles, was links und rechts gleich ist, verschwindet**, meist Gesang und Bass |
| SEND oder OUTPUT an einen Stereo-Eingang (links/rechts) anschließen | Mono-Eingang benutzen | **Klingt hohl, und in Mono abgespielt ist der ganze Ton weg** |
| Ein Gitarrenpedal an RETURN mit COARSE 0 dB betreiben | Gitarrenpedale immer mit COARSE −20 dB, siehe [Pedale](3_Dokumentation/3_Geraete.md#pedale) | **Dünner Ton, Brummen** |
| An SEND oder OUTPUT XLR und Klinke gleichzeitig benutzen, auch ohne 48 V | Pro Anschluss nur ein Gerät | **Leiser, und es kann brummen** |
| COARSE nach Gefühl einstellen | Stellung [passend zum Gerät](3_Dokumentation/3_Geraete.md#an-return) wählen | **Zu laut oder zu leise** |

### Damit es nicht brummt

| Nicht machen | Stattdessen | Sonst |
|---|---|---|
| OUTPUT an einen Eingang mit nur einer Tonleitung anschließen: Cinch, Mono-Klinke, Insert-Buchse am Mischpult | Einen Eingang mit zwei Tonleitungen nehmen: XLR oder eine Klinkenbuchse mit der Aufschrift „BAL“ oder „BALANCED“. [Warum?](3_Dokumentation/3_Geraete.md#eine-oder-zwei-tonleitungen) | **Es brummt, und die Regler (−34 dB, FINE) machen kaum leiser** |
| Mono-Klinkenkabel (TS) an SEND oder OUTPUT benutzen | Stereo-Klinkenkabel (TRS), Ausnahme siehe [Pedale](3_Dokumentation/3_Geraete.md#pedale) | **Es brummt, eine Leitung liegt auf Masse** |
| An SEND oder RETURN Kabel benutzen, deren Steckergehäuse mit Pin 1 verbunden ist | Kabel mit freiem Steckergehäuse | **Brummschutz wirkt nicht mehr** |

## Wenn etwas nicht stimmt

| Wenn | Dann | Grund |
|---|---|---|
| Bei WET kommt kein Ton | SEND auf ON stellen, Gerät an SEND und RETURN prüfen | Bei SEND OFF erhält die Bearbeitung kein Signal |
| DRY ist plötzlich viel leiser | SEND auf OFF stellen. Wird es wieder laut, Kabel und Gerät an SEND prüfen | Kurzschluss an SEND |
| WET bleibt leiser als DRY, auch mit FINE ganz rechts | FINE nach links, COARSE auf 0 dB und [neu angleichen](3_Dokumentation/8_Pegel.md#wet-so-laut-machen-wie-dry). Reicht das nicht, das Gerät an RETURN lauter stellen. Pedale bleiben auf −20 dB | Die Box kann nicht verstärken |
| DRY und WET sind verzerrt | Hängt ein Line-Gerät (zum Beispiel ein Keyboard) an INPUT und gehen SEND und OUTPUT in Mikrofoneingänge? Dann INPUT auf −34 dB stellen | Line-Geräte sind für Mikrofoneingänge zu laut |
| Nur WET ist verzerrt | Das Gerät zwischen SEND und RETURN leiser stellen | Dieses Gerät ist übersteuert oder gibt zu viel Pegel aus |
| Bei WET pfeift es | Am Interface oder Mischpult prüfen, dass der Ton von OUTPUT nicht wieder zu RETURN geschickt wird, siehe [Rückkopplung](3_Dokumentation/3_Geraete.md#an-return) | Der Ton läuft im Kreis und schaukelt sich auf |
| Es brummt trotz richtiger Kabel | Pedale mit Batterie betreiben, sonst Line-Übertrager, siehe [Brummen](3_Dokumentation/9_Brummen.md#was-trotzdem-brummen-kann) | Störung über Netzteile oder Schutzleiter |
| 48 V waren versehentlich an | Vor dem Umstecken [entladen](3_Dokumentation/5_Schutzkonzept.md#48-v-phantomspeisung) | Die Kondensatoren bleiben geladen, das nächste Gerät bekommt einen Stoß |

## Dateien

| Ordner | Inhalt |
|---|---|
| [`1_Bestellung`](1_Bestellung/README.md) | was wo gekauft wird, dazu ein Ordner je Händler: Platinen (JLCPCB), Metallgehäuse (JLCCNC), Einkaufsliste (Mouser) |
| [`2_Quelldateien`](2_Quelldateien/README.md) | KiCad-Platinen und Gehäuse (3D-Modell, Beschriftung), dazu die Programme zum Erzeugen |
| [`3_Dokumentation`](3_Dokumentation/README.md) | Anforderungen, Schaltung, Geräte, Gehäuse, Schutz, Nachbauen und mehr |
| [`4_Bilder`](4_Bilder) | Front, Gehäuse, Platine, Schaltplan |
| [`5_Tests`](5_Tests/README.md) | Prüfprogramme und Ergebnisse, mit Erklärung jeder Datei |

## Schaltung und Platine

![Schaltplan](4_Bilder/schaltplan.png)

**Schalterplatine**, hinter der Front:

![Schalterplatine, Vorder- und Rückseite](4_Bilder/schalterplatine.png)

**Buchsenplatine**, dahinter, mit allen Buchsen und dem Brummschutz:

![Buchsenplatine, Vorder- und Rückseite](4_Bilder/buchsenplatine.png)

![3D-Modell, auseinandergezogen](4_Bilder/box_explosion.png)

## Nachbauen

[**Anleitung zum Nachbauen**](3_Dokumentation/7_Nachbauen.md), von der Bestellung bis zur ersten Messung. Löten ist nicht nötig, nur stecken und schrauben.

## Offen

- [ ] Gehäuse seitlich aneinander stecken oder ineinander schieben können, für mehrere Kanäle nebeneinander. Die Seiten sind bei V23 glatt, dort steht nichts mehr im Weg
- [ ] Mini-Schalter prüfen, mit dem auch Stereo-Geräte direkt passen, siehe [Idee](3_Dokumentation/6_Alternativen.md#idee-schalter-für-stereo-geräte)
- [ ] **Vor dem Bestellen** bei JLCPCB [nachfragen](1_Bestellung/README.md#platinen-bei-jlcpcb), ob Buchsen über den Platinenrand stehen dürfen und ob die Muttern der Klinkenbuchsen mitkommen, dann den Lagerbestand prüfen
- [ ] Folienkabel: Bezugsquelle festlegen, Mouser ist nicht bestätigt
- [ ] Am ersten Aufbau nach Gehör prüfen, ob FINE bei COARSE 0 dB unter −15 dB fein genug regelt
- [ ] Platinen und Gehäusezeichnung in Originalgröße ausdrucken und mit echten Teilen vergleichen
- [ ] Einen Kanal bauen und messen
- [ ] Bei JLCCNC die [vier Punkte zum Gehäuse](1_Bestellung/README.md#gehäuse-bei-jlccnc) bestätigen lassen

**Stand V23 (30.12.2026):** am Rechner geprüft, aber noch nicht gebaut und nicht gemessen.
