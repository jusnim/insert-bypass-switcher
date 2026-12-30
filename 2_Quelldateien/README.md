# Quelldateien

Alles, woraus Platine und Gehäuse entstehen. Fertige Dateien zum Bestellen liegen unter [Bestellung](../1_Bestellung/README.md).

## Platine

| Datei in [`Platine`](Platine) | Aufgabe |
|---|---|
| `insert_bypass_switcher_v22.kicad_pcb` | die Platine, mit KiCad zu öffnen |
| `platine_erzeugen.py` | erzeugt die Platine und die Bestückungsdatei (CPL) |
| `platine_bild.py` | zeichnet das Bild der Platine |
| `schaltplan_bild.py` | zeichnet den Schaltplan |

### Platine neu erzeugen

Alle Befehle im Hauptordner des Projekts ausführen. `platine_erzeugen.py` nutzt die Python-Schnittstelle `pcbnew` von KiCad. Die vorliegenden Daten stammen aus KiCad 7.0.11. Das Skript erwartet die Footprints unter `/usr/share/kicad/footprints/` (Linux).

```bash
mkdir -p build && cd build
python3 ../2_Quelldateien/Platine/platine_erzeugen.py
cd ..
```

Es schreibt die KiCad-Platine, `bestueckung_cpl_v22.csv` und den Prüfbericht `drc.rpt` in den aktuellen Ordner. Nach Änderungen an Bauteilen sucht `--suche` neue Leiterbahnen, das dauert mehrere Minuten. `platine_bild.py <platine> <bild.png>` erzeugt das Bild der Platine, `schaltplan_bild.py <bild.svg>` den Schaltplan. Danach die Gerber-Dateien neu exportieren und alle Dateien aus `gerber` außer `.gbrjob` als `gerber_v22.zip` packen. Platine, ZIP und CPL gehören immer zusammen, sonst meldet der [Test der Bestelldaten](../5_Tests/README.md) einen Fehler:

```bash
P=build/insert_bypass_switcher_v22.kicad_pcb
mkdir -p build/gerber
kicad-cli pcb export gerbers -o build/gerber/ --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts $P
kicad-cli pcb export drill -o build/gerber/ --format excellon --excellon-separate-th $P
```

## Gehäuse

| Datei in [`Gehaeuse`](Gehaeuse) | Aufgabe |
|---|---|
| `box_komplett.step` | die ganze Box mit allen Teilen |
| `gehaeuse.stl`, `deckel.stl` | Gehäuse mit Abstandshaltern und Deckel, nur zum Ansehen und für die Tests |
| `beschriftung/` | Aufdruck aller Seiten als Vektorgrafik, rechts die Kurzanleitung |
| `platine_lesen.py` | schreibt die Bauteilpositionen der Platine als JSON für die anderen Programme |
| `gehaeuse_modell.py` | erzeugt das 3D-Modell (STEP, STL) und meldet Kollisionen. Alle Maße des Gehäuses stehen hier |
| `zeichnung.py` | zeichnet aus dem Modell die Fertigungszeichnungen und die Druckvorlage |
| `beschriftung.py` | zeichnet die Beschriftung und die Bilder von Front und Gehäuse |
| `modelle_laden.sh` | lädt die 3D-Modelle der Hersteller. Sie gehören Neutrik und liegen deshalb nicht im Repository |
| `ansicht_bauen.py`, `ansicht.html` | drehbare 3D-Ansicht im Browser |

### Gehäuse neu erzeugen

```bash
P=2_Quelldateien/Platine/insert_bypass_switcher_v22.kicad_pcb
mkdir -p build/beschriftung
python3 2_Quelldateien/Gehaeuse/platine_lesen.py $P build/platine.json
python3 2_Quelldateien/Gehaeuse/gehaeuse_modell.py build/platine.json build/gehaeuse
python3 2_Quelldateien/Gehaeuse/zeichnung.py build/platine.json 1_Bestellung/JLCCNC
python3 2_Quelldateien/Gehaeuse/beschriftung.py build/beschriftung
```

Danach `gehaeuse.step` und `deckel.step` nach `1_Bestellung/JLCCNC` kopieren, die STL-Dateien und `box_komplett.step` nach `2_Quelldateien/Gehaeuse`, die Beschriftung nach `2_Quelldateien/Gehaeuse/beschriftung`.

3D-Ansicht mit den Originalmodellen. Danach `build/ansicht.html` öffnen, sie lädt `modell.js` aus demselben Ordner und braucht Internet:

```bash
sh 2_Quelldateien/Gehaeuse/modelle_laden.sh build/modelle
python3 2_Quelldateien/Gehaeuse/ansicht_bauen.py build/platine.json 4_Bilder/platine.png build/modelle build/modell.js
cp 2_Quelldateien/Gehaeuse/ansicht.html build/
```

Nötig sind `cadquery`, `trimesh`, `pillow`, `curl`, `rsvg-convert` (Paket librsvg2-bin) sowie `pdftocairo` und `pdfunite` (Paket poppler-utils).
