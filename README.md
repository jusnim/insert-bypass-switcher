# Insert Bypass Switcher

Passive Box, die ein Mikrofon zwischen Original (INPUT) und bearbeitetem Signal (RETURN) umschaltet und das Original gleichzeitig an den PC weitergibt. Sie braucht keinen Strom. Pro Mikrofon wird eine Box gebaut.

> **Stand V18 (29.12.2026):** gezeichnet, aber noch nicht gebaut und nicht gemessen. Neu sind ein Schutz gegen 48-V-Entladung, stärkere Massedioden und ein fester Gehäusekontakt. Die PDF beschreibt V16: Bei Schaltplan, Bauteilen und Schraublöchern gilt diese README.

<p>
  <img src="2_Bilder/front.png" alt="Frontplatte mit Schaltern, Regler und farbigem Signalweg" width="380">
</p>

## Signalweg

```mermaid
flowchart LR
    Mikrofon -->|INPUT| Box[Insert Bypass Switcher]
    Box -->|OUTPUT| Mischpult
    Box -->|"SEND: Original"| Interface
    Interface -->|"RETURN: bearbeitet"| Box
    Interface <-->|USB| PC
```

## Bedienung

| Element | Stellungen | Aufgabe |
|---|---|---|
| INPUT (SW5) | 0 dB / MIC, −34 dB / LINE | passt den Eingang an Mikrofon oder Line-Gerät an |
| OUTPUT SOURCE (SW1) | INPUT, RETURN | wählt, was am OUTPUT ankommt |
| SEND (SW3) | ON, OFF | gibt das Original an das Interface oder legt SEND auf Masse |
| RETURN LEVEL COARSE (SW4) | 0 dB, −20 dB | Pegel von RETURN grob |
| RETURN LEVEL FINE (RV1) | stufenlos | Pegel von RETURN fein, zusammen mit COARSE −20 dB etwa −20 bis −53 dB; bei COARSE 0 dB ohne Wirkung |

In Stellung RETURN mit SEND OFF kommt kein Ton, weil das Interface dann kein Signal erhält.

## Wichtig

- **Keine Phantomspeisung (48 V)** an Mischpult und Interface einschalten. Kondensatormikrofone gehen nicht.
- **Keine Lautsprecherausgänge** von Verstärkern anschließen.
- An SEND und OUTPUT nur Stereo-Klinkenkabel (TRS) verwenden.
- Pin 1 von SEND und RETURN darf ein Metallgehäuse nicht berühren, sonst ist der Ground Loop Breaker überbrückt.
- Der Schutzleiter am Netzstecker bleibt immer angeschlossen.

## Dateien

| Ordner | Inhalt |
|---|---|
| [`1_JLCPCB_Bestellung`](1_JLCPCB_Bestellung) | Gerber, Stückliste (BOM) und Bestückungspositionen (CPL) |
| [`2_Bilder`](2_Bilder) | Front, Gehäuse, Platine, Schaltplan |
| [`3_Dokumentation`](3_Dokumentation/Dokumentation.pdf) | komplettes Dokument als PDF: Anforderungen, Bauteilwahl, Gehäuse, Alternativen |
| [`Schutzkonzept.md`](3_Dokumentation/Schutzkonzept.md) | was kaputtgehen kann und was dagegen hilft |
| [`4_Quelldateien`](4_Quelldateien) | KiCad-Platine und Python-Skript zum Erzeugen |

## Schaltung und Platine

![Schaltplan](2_Bilder/schaltplan.png)

D5 bis D8 und R14 bis R17 schützen angeschlossene Geräte, falls doch einmal 48 V anliegen und kurzgeschlossen werden. Einzelheiten stehen im [Schutzkonzept](3_Dokumentation/Schutzkonzept.md).

![Platine, Vorder- und Rückseite](2_Bilder/platine.png)

Die Platine ist 54 × 64 mm groß, das [Gehäuse](2_Bilder/gehaeuse.png) 60 × 70 × 66 mm.

## Nachbauen

### 1. Platine bei JLCPCB bestellen

1. `gerber_v18.zip` hochladen, nicht entpacken.
2. Bestückung wählen, dann `stueckliste_bom_v18.csv` und `bestueckung_cpl_v18.csv` hochladen.
3. In der Vorschau prüfen: Strich von D1 bis D4 und Plus von C2 bis C5 müssen zur Markierung auf der Platine passen.
4. Zuerst die kleinste Menge bestellen.

### 2. Von Hand löten (pro Box)

| Anzahl | Teil | Typ |
|---|---|---|
| 4 | Schalter | Multicomp Pro 2MD1T2B2M2RE (Farnell 9472991) |
| 1 | Poti 1 kΩ, logarithmisch | Alpha RV09AF-40-20K-A1K (Tayda A-1879) |
| 2 | Kombibuchse für INPUT und RETURN | Neutrik NCJ6FI-S |
| 2 | XLR-Buchse für SEND und OUTPUT | Neutrik NC3MD-L-1 |
| 1 | Klinkenbuchse für OUTPUT | Neutrik NMJ6HCD2 |
| 1 | Klinkenbuchse für SEND | Metallgehäuse: mit Kunststoffring, Typ noch offen. Kunststoffgehäuse: NMJ6HCD2 |

### 3. In das Gehäuse einbauen

- Am Schraubloch oben links (H1, blanker Ring, hinten mit CHASSIS beschriftet) einen **Abstandshalter aus Metall** verwenden. Er verbindet GND mit dem Metallgehäuse. Die Kontaktstelle am Gehäuse muss blank sein.
- An den drei anderen Löchern **Abstandshalter und Schrauben aus Kunststoff** verwenden oder isolieren.
- Kabel an der Platine gegen Zug sichern.

## Platine neu erzeugen

`platine_erzeugen.py` nutzt die Python-Schnittstelle `pcbnew` von KiCad. Die vorliegenden Daten stammen aus KiCad 7.0.11. Das Skript erwartet die Footprints unter `/usr/share/kicad/footprints/` (Linux).

```bash
mkdir -p build && cd build
python3 ../4_Quelldateien/platine_erzeugen.py
```

Es schreibt die KiCad-Platine, `bestueckung_cpl_v18.csv` und den Prüfbericht `drc.rpt` in den aktuellen Ordner. Nach Änderungen an Bauteilen sucht `--suche` neue Leiterbahnen, das dauert mehrere Minuten. `platine_bild.py <platine> <bild.png>` erzeugt das Bild der Platine, `schaltplan_bild.py <bild.svg>` den Schaltplan. Gerber-Dateien müssen danach aus KiCad exportiert werden.

## Offen

- [ ] Verzögerung über Interface und PC testen, bevor Platinen bestellt werden
- [ ] Platine in Originalgröße ausdrucken und mit echten Teilen vergleichen
- [ ] Klinkenbuchse mit Kunststoffring für SEND aussuchen
- [ ] Einen Kanal bauen und messen
- [ ] Bohrschablone für das Metallgehäuse zeichnen
