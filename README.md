# Insert Bypass Switcher

Diese passive Box schaltet ein Audiosignal zwischen Original (INPUT) und bearbeitetem Signal (RETURN) um. Das Original lässt sich dabei die ganze Zeit über SEND ausgeben, egal ob gerade DRY oder WET gewählt ist. Sie braucht keinen Strom. Pro Mono-Kanal wird eine Box gebaut.

Entstanden ist sie für Mikrofone, sie funktioniert aber auch mit Line-Geräten wie Keyboards, Effektgeräten und Mischpulten.

> **Stand V22 (30.12.2026):** am Rechner geprüft, aber noch nicht gebaut und nicht gemessen. Die Schaltung ist auf möglichst wenig Brummen ausgelegt. Dafür endet FINE rechts bei −3 dB statt 0 dB, und C2 bis C5 werden nach der Lieferung kurz nachgemessen.

<p>
  <img src="4_Bilder/front.png" alt="Frontplatte mit Schaltern, Regler und farbigem Signalweg" width="380">
</p>

## Signalweg

```mermaid
flowchart LR
    Quelle["Quelle<br/>Mikrofon oder Line"] -->|INPUT| Box[Insert Bypass Switcher]
    Box -->|OUTPUT| Ziel["Ziel<br/>z. B. Mischpult"]
    Box -->|"SEND: Original"| FX["Externe Bearbeitung<br/>z. B. Effektgerät oder Interface"]
    FX -->|"RETURN: bearbeitet"| Box
```

## Bedienung

| Element | Stellungen | Aufgabe |
|---|---|---|
| INPUT (SW5) | 0 dB, −34 dB LINE → MIC | **0 dB:** Signal geht unverändert durch, für Mikrofon → Mikrofoneingang und Line → Line-Eingang. **−34 dB:** nur wenn ein Line-Gerät an INPUT hängt, OUTPUT und SEND aber an Mikrofoneingängen |
| Umschalter (SW1) | DRY, WET | wählt, was am OUTPUT ankommt: DRY ist das Original von INPUT, WET das bearbeitete Signal von RETURN. Auf der Platine heißt er OUTPUT SOURCE mit INPUT und RETURN |
| SEND (SW3) | ON, OFF | ON gibt das Original dauerhaft aus, egal ob DRY oder WET gewählt ist. OFF legt SEND auf Masse |
| RETURN LEVEL COARSE (SW4) | 0 dB, −20 dB | senkt RETURN zusätzlich um etwa 20 dB |
| RETURN LEVEL FINE (RV1) | stufenlos | Pegel von RETURN fein, von −3 dB (rechts) bis etwa −37 dB (links), immer zusätzlich zu COARSE |

In Stellung WET mit SEND OFF kommt kein Ton, weil die Bearbeitung dann kein Signal erhält.

Ist DRY plötzlich viel leiser, SEND auf OFF stellen. Wird es wieder laut, hat das Kabel oder das Gerät an SEND einen Kurzschluss.

## Wichtig

Die wichtigsten Regeln stehen auch auf der Box: Warnungen an den Buchsen und eine Kurzanleitung auf der rechten Seite.

### Damit nichts kaputtgeht

| Grund | Nicht machen | Stattdessen |
|---|---|---|
| **48 V können angeschlossene Geräte beschädigen.** Sie kommen meist aus Mischpult oder Interface an SEND und OUTPUT | Phantomspeisung (48 V) an einem angeschlossenen Gerät einschalten. An manchen Mischpulten gilt der Schalter für mehrere Kanäle | Kondensatormikrofone mit einem [externen Speisegerät](3_Dokumentation/5_Schutzkonzept.md#48-v-phantomspeisung) vor INPUT betreiben |
| **Die Schutzdioden können durchbrennen und heiß werden**, ab etwa 17 V Spitze in Stellung 0 dB. Die Spannung erreicht dann die Geräte an SEND und OUTPUT | Endstufen-Ausgänge an INPUT oder RETURN anschließen (NO POWER AMP OUTPUTS), also Ausgänge für Lautsprecher ohne eigenen Verstärker | Line-Ausgänge benutzen, auch solche, die sonst zu Aktivboxen führen |
| **48 V kommen von einer Buchse zur anderen**, weil XLR und Klinke direkt verbunden sind | an SEND oder an OUTPUT XLR und Klinke gleichzeitig benutzen | jeweils nur eine Buchse benutzen |
| **Stromschlag.** Die Box schützt nicht davor | den Schutzleiter am Netzstecker abkleben oder abtrennen | der Schutzleiter bleibt immer angeschlossen, auch wenn es brummt |

### Damit der Ton stimmt

| Grund | Nicht machen | Stattdessen |
|---|---|---|
| **Gesang verschwindet.** Was links und rechts gleich ist, löscht sich aus | an INPUT oder RETURN einen Stereo-Ausgang (links/rechts, zum Beispiel PC, Handy oder Kopfhörer) mit einem Stereokabel anschließen | einen Adapter nehmen, der beide Kanäle zu Mono mischt oder in zwei Stecker trennt, und dann nur einen Kanal anschließen. Einen Mono-Stecker nicht direkt in die Stereo-Buchse des Geräts stecken, er schließt den rechten Kanal kurz |
| **Der Ton verschwindet in Mono** | SEND oder OUTPUT an einen Stereo-Eingang (links/rechts) anschließen, zum Beispiel an PC oder Recorder | an einen Mono-Eingang anschließen |
| **Der Ton wird leiser und dünner, und es brummt** | ein Gitarrenpedal an RETURN mit COARSE 0 dB betreiben | Gitarrenpedale immer mit COARSE −20 dB, siehe [Mikrofon, Interface und Pedal zusammen](3_Dokumentation/3_Geraete.md#mikrofon-interface-und-pedal-zusammen) |
| **Der Eingang übersteuert oder das Signal ist zu leise** | COARSE nach Gefühl einstellen | Line-Geräte mit −20 dB, wenn OUTPUT an einem Mikrofoneingang hängt. An einem Line-Eingang COARSE 0 dB und FINE weit rechts |

### Damit es nicht brummt

| Grund | Nicht machen | Stattdessen |
|---|---|---|
| **−34 dB und FINE wirken kaum, und es kann brummen** | OUTPUT an unsymmetrische Eingänge anschließen. Auch Insert-Buchsen am Mischpult sind trotz Stereoklinke unsymmetrisch | OUTPUT nur an symmetrische Eingänge, mit XLR oder Stereoklinke (TRS) |
| **Eine Mono-Klinke legt eine der beiden Leitungen auf Masse** | Mono-Klinkenkabel (TS) an SEND oder OUTPUT benutzen | nur Stereo-Klinkenkabel (TRS). Für Pedale siehe [Geräte](3_Dokumentation/3_Geraete.md#pedale) |
| **Die Trennung der Massen (Ground Loop Breaker) wird überbrückt** | Kabel an SEND oder RETURN benutzen, deren Steckergehäuse mit Pin 1 verbunden ist | Kabel, bei denen das Steckergehäuse frei ist. Pin 1 von SEND und RETURN darf das Metallgehäuse nicht berühren, beim Einbau bleibt dort der Kontakt G frei |

## Dateien

| Ordner | Inhalt |
|---|---|
| [`1_Bestellung`](1_Bestellung/README.md) | was wo gekauft wird, dazu ein Ordner je Händler: Platine (JLCPCB), Metallgehäuse (JLCCNC), Einkaufslisten (Mouser, Thomann) |
| [`2_Quelldateien`](2_Quelldateien/README.md) | KiCad-Platine und Gehäuse (3D-Modell, Beschriftung), dazu die Programme zum Erzeugen |
| [`3_Dokumentation`](3_Dokumentation/README.md) | [Anforderungen](3_Dokumentation/1_Anforderungen.md), [Schaltung](3_Dokumentation/2_Schaltung.md), [Geräte](3_Dokumentation/3_Geraete.md), [Gehäuse](3_Dokumentation/4_Gehaeuse.md), [Alternativen](3_Dokumentation/6_Alternativen.md), [Nachbauen](3_Dokumentation/7_Nachbauen.md) |
| [`5_Schutzkonzept.md`](3_Dokumentation/5_Schutzkonzept.md) | was kaputtgehen kann und was dagegen hilft |
| [`4_Bilder`](4_Bilder) | Front, Gehäuse, Platine, Schaltplan |
| [`5_Tests`](5_Tests/README.md) | Prüfprogramme und Ergebnisse, mit Erklärung jeder Datei |

## Schaltung und Platine

![Schaltplan](4_Bilder/schaltplan.png)

D5 bis D8 und R14 bis R17 schützen angeschlossene Geräte, falls doch einmal 48 V anliegen und kurzgeschlossen werden. Einzelheiten stehen im [Schutzkonzept](3_Dokumentation/5_Schutzkonzept.md).

![Platine, Vorder- und Rückseite](4_Bilder/platine.png)

Die Platine ist 54 × 64 mm groß, das [Gehäuse](4_Bilder/gehaeuse.png) 60 × 70 × 68 mm.

![3D-Modell, auseinandergezogen](4_Bilder/box_explosion.png)

## Nachbauen

[**Anleitung zum Nachbauen**](3_Dokumentation/7_Nachbauen.md): bestellen, Elkos prüfen, einbauen, messen. Was wo gekauft wird, steht unter [Bestellung](1_Bestellung/README.md).

## Offen

- [ ] Vor dem Bestellen den [Lagerbestand bei JLCPCB](1_Bestellung/README.md#platine-bei-jlcpcb) prüfen
- [ ] Am ersten Aufbau nach Gehör prüfen, ob FINE bei COARSE 0 dB unter −15 dB fein genug regelt
- [ ] Platine und Gehäusezeichnung in Originalgröße ausdrucken und mit echten Teilen vergleichen
- [ ] Einen Kanal bauen und messen
- [ ] Bei JLCCNC die [vier Punkte zum Gehäuse](1_Bestellung/README.md#gehäuse-bei-jlccnc) bestätigen lassen
