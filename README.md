# Insert Bypass Switcher

Diese passive Box schaltet ein Audiosignal zwischen Original (INPUT) und bearbeitetem Signal (RETURN) um. Das Original lässt sich dabei die ganze Zeit über SEND ausgeben, egal ob gerade DRY oder WET gewählt ist. Sie braucht keinen Strom. Pro Mono-Kanal wird eine Box gebaut.

Entstanden ist sie für Mikrofone, sie funktioniert aber auch mit Line-Geräten wie Keyboards, Effektgeräten und Mischpulten.

<p>
  <img src="4_Bilder/box_zu.png" alt="3D-Modell der fertigen Box" width="420">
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

| Element | Stellung | Aufgabe |
|---|---|---|
| **INPUT** (SW5) | 0 dB | Signal geht unverändert durch: Mikrofon → Mikrofoneingang, Line → Line-Eingang |
| | −34 dB LINE → MIC | macht ein Line-Gerät an INPUT leise genug für Mikrofoneingänge an OUTPUT und SEND |
| **Umschalter** (SW1) | DRY | OUTPUT bekommt das Original von INPUT |
| | WET | OUTPUT bekommt das bearbeitete Signal von RETURN |
| **SEND** (SW3) | ON | gibt das Original dauerhaft aus, bei DRY und WET |
| | OFF | SEND ist stumm |
| **RETURN LEVEL COARSE** (SW4) | 0 dB | RETURN wird nicht zusätzlich gesenkt |
| | −20 dB | senkt RETURN um etwa 20 dB |
| **RETURN LEVEL FINE** (RV1) | rechts | −3 dB, lauteste Stellung |
| | links | etwa −37 dB, dazwischen stufenlos, immer zusätzlich zu COARSE |

**Notiz:** In Stellung WET mit SEND OFF kommt kein Ton, weil die Bearbeitung dann kein Signal erhält.

## Wichtig

Die wichtigsten Regeln stehen auch auf der Box: Warnungen an den Buchsen und eine Kurzanleitung auf der rechten Seite.

### Damit nichts kaputtgeht

| Grund | Nicht machen | Stattdessen |
|---|---|---|
| **48 V beschädigen Geräte** | Phantomspeisung an einem angeschlossenen Mischpult oder Interface einschalten. Der Schalter gilt oft für mehrere Kanäle | Kondensatormikrofone mit [externem Speisegerät](3_Dokumentation/5_Schutzkonzept.md#48-v-phantomspeisung) vor INPUT |
| **48 V wandern weiter** | an SEND oder OUTPUT XLR und Klinke gleichzeitig benutzen, sie sind direkt verbunden | jeweils nur eine Buchse benutzen |
| **Dioden brennen durch** | Endstufen-Ausgänge an INPUT oder RETURN anschließen (NO POWER AMP OUTPUTS), also Ausgänge für passive Lautsprecher | Line-Ausgänge, auch solche für Aktivboxen |
| **Stromschlag** | den Schutzleiter am Netzstecker abkleben oder abtrennen, auch nicht gegen Brummen | Schutzleiter immer angeschlossen lassen |

### Damit der Ton stimmt

| Grund | Nicht machen | Stattdessen |
|---|---|---|
| **Gesang verschwindet** | an INPUT oder RETURN einen Stereo-Ausgang (links/rechts, zum Beispiel PC oder Handy) mit Stereokabel anschließen | Adapter, der zu Mono mischt, oder [nur einen Kanal](3_Dokumentation/3_Geraete.md) anschließen |
| **Ton fehlt in Mono** | SEND oder OUTPUT an einen Stereo-Eingang (links/rechts) anschließen | Mono-Eingang benutzen |
| **Dünner Ton, Brummen** | ein Gitarrenpedal an RETURN mit COARSE 0 dB betreiben | Gitarrenpedale immer mit COARSE −20 dB, siehe [Pedale](3_Dokumentation/3_Geraete.md#pedale) |
| **Zu laut oder zu leise** | COARSE nach Gefühl einstellen | Line-Geräte mit −20 dB, wenn OUTPUT an einem Mikrofoneingang hängt. An einem Line-Eingang COARSE 0 dB und FINE weit rechts |
| **DRY plötzlich viel leiser** | weiterspielen, ohne SEND zu prüfen | SEND auf OFF stellen. Wird es wieder laut, hat das Kabel oder Gerät an SEND einen Kurzschluss |

### Damit es nicht brummt

| Grund | Nicht machen | Stattdessen |
|---|---|---|
| **Unsymmetrischer Eingang** | OUTPUT an Cinch, Mono-Klinke oder Insert-Buchsen anschließen, −34 dB und FINE wirken dort kaum | symmetrische Eingänge mit XLR oder Stereoklinke (TRS) |
| **Leitung liegt auf Masse** | Mono-Klinkenkabel (TS) an SEND oder OUTPUT benutzen | Stereo-Klinkenkabel (TRS), Ausnahme siehe [Pedale](3_Dokumentation/3_Geraete.md#pedale) |
| **Massen verbunden** | an SEND oder RETURN Kabel benutzen, deren Steckergehäuse mit Pin 1 verbunden ist | Kabel mit freiem Steckergehäuse |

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

**Stand V22 (30.12.2026):** am Rechner geprüft, aber noch nicht gebaut und nicht gemessen.
