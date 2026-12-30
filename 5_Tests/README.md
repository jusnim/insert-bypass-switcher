# Tests

Alles wird gerechnet oder am 3D-Modell geprüft, gemessen ist noch nichts. Die Programme liegen in [`Skripte`](Skripte), die Berichte in [`Ergebnisse`](Ergebnisse).

## Ergebnisse

| Bericht | Frage | Erzeugt von |
|---|---|---|
| [Schaltung](Ergebnisse/ergebnis_schaltung.md) | Stimmen Pegel, Brummen, Schutz und Bauteilausfälle? | `schaltung_testen.py` |
| [Szenarien](Ergebnisse/ergebnis_szenarien.md) | Funktioniert es mit allen Geräten in allen Stellungen, und findet die Messtabelle Aufbaufehler? | `szenarien_testen.py` |
| [Ende zu Ende](Ergebnisse/ergebnis_ende_zu_ende.md) | Ergibt sich aus den Bestelldateien eine funktionierende Box? | von Hand geschrieben, `ende_zu_ende_testen.py` vergleicht die wichtigsten Zahlen |

## Skripte

### Schaltung und Bestellung

| Datei | Aufgabe |
|---|---|
| `schaltung_testen.py` | rechnet die Schaltung so durch, wie sie in beiden KiCad-Platinen und den Folienkabeln steht, auch den Unfall mit 48 V |
| `szenarien_testen.py` | rechnet alle Schalterstellungen mit allen Gerätearten und prüft, ob das Multimeter Aufbaufehler findet |
| `bestelldaten_testen.py` | vergleicht Gerber, Stückliste und Bestückung mit der Platine, einmal je Platine |
| `ende_zu_ende_testen.py` | baut aus den Bestelldateien am Rechner eine Box, misst und benutzt sie. Schreibt auf Wunsch Hörproben |
| `ende_zu_ende_daten.json` | Werte und Maße der Bauteile laut Hersteller, mit Quelle |
| `sollwerte.json` | Toleranzen und verlangte Grenzwerte für Gehäuse, Schaltung und Platine, Kennlinien des Potis |
| `gemeinsam.py` | liest Sollwerte aus Doku, Stückliste, Platine und den beiden JSON-Dateien, damit so wenig Zahlen wie möglich in den Tests selbst stehen |

### Gehäuse und Einbau

| Datei | Aufgabe |
|---|---|
| `passung_testen.py` | prüft Maße und Toleranzen und vergleicht Modell, Doku, Bestelldateien und Zeichnungen |
| `einbau_testen.py` | schiebt alle Teile am 3D-Modell hinein: Lässt sich die Box zusammenbauen? |

### Passen alle Dateien zusammen?

| Datei | Aufgabe |
|---|---|
| `lieferstand_luecken.py` | Aufdruck, Gerber, Stückliste, Bilder, Schaltplanwerte und Links |
| `lieferstand_zahlen.py` | rechnet die Zahlen aus README und Doku nach |
| `lieferstand_texte.py` | wichtige Warnungen und Einbausätze sind vorhanden, Berichte sind aktuell |
| `lieferstand_mechanik.py` | Bestelldateien des Gehäuses, Gesamtmodell und Zeichnung als Bild gemessen |

## Starten

Vorher einmal [einrichten](../2_Quelldateien/README.md#einrichten). Ein Programm mit Fehlern endet mit einer Zeile `FEHLER`.

```bash
# In den Hauptordner des Projekts wechseln, egal in welchem Unterordner man gerade ist
cd "$(git rev-parse --show-toplevel)"
P=2_Quelldateien/Platine
mkdir -p build
python3 5_Tests/Skripte/schaltung_testen.py $P build/bericht.md
python3 5_Tests/Skripte/szenarien_testen.py $P build/szenarien.md
python3 5_Tests/Skripte/bestelldaten_testen.py $P/schalterplatine_v23.kicad_pcb 1_Bestellung/JLCPCB/Schalterplatine
python3 5_Tests/Skripte/bestelldaten_testen.py $P/buchsenplatine_v23.kicad_pcb 1_Bestellung/JLCPCB/Buchsenplatine
python3 5_Tests/Skripte/ende_zu_ende_testen.py . --wav=build
python3 5_Tests/Skripte/lieferstand_luecken.py
python3 5_Tests/Skripte/lieferstand_zahlen.py
python3 5_Tests/Skripte/lieferstand_texte.py
```

Gehäuse. Die ersten beiden Befehle erzeugen das Modell mit den [Gehäuseprogrammen](../2_Quelldateien/README.md#gehäuse):

```bash
# In den Hauptordner des Projekts wechseln, egal in welchem Unterordner man gerade ist
cd "$(git rev-parse --show-toplevel)"
P=2_Quelldateien/Platine
python3 2_Quelldateien/Gehaeuse/platine_lesen.py $P/schalterplatine_v23.kicad_pcb $P/buchsenplatine_v23.kicad_pcb build/platine.json
python3 2_Quelldateien/Gehaeuse/gehaeuse_modell.py build/platine.json build/gehaeuse
python3 5_Tests/Skripte/passung_testen.py build/platine.json
python3 5_Tests/Skripte/lieferstand_mechanik.py
```

Einbautest mit den Originalmodellen der Hersteller:

```bash
# In den Hauptordner des Projekts wechseln, egal in welchem Unterordner man gerade ist
cd "$(git rev-parse --show-toplevel)"
sh 2_Quelldateien/Gehaeuse/modelle_laden.sh build/modelle
python3 5_Tests/Skripte/einbau_testen.py build/platine.json --modelle=build/modelle
```
