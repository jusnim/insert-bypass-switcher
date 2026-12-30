# Quelldateien

Alles, woraus Platinen und Gehäuse entstehen. Fertige Dateien zum Bestellen liegen unter [Bestellung](../1_Bestellung/README.md).

## Einrichten

Nötig ist Linux mit KiCad 7 (die Dateien stammen aus 7.0.11), dazu diese Pakete (Debian und Ubuntu):

```bash
sudo apt install kicad kicad-footprints ngspice curl librsvg2-bin poppler-utils python3-venv
# In den Hauptordner des Projekts wechseln, egal in welchem Unterordner man gerade ist
cd "$(git rev-parse --show-toplevel)"
# Eigene Python-Umgebung anlegen. --system-site-packages, damit Python auch pcbnew von KiCad findet
python3 -m venv --system-site-packages build/venv
. build/venv/bin/activate
pip install -r requirements.txt
```

Die Python-Pakete stehen in [`requirements.txt`](../requirements.txt). In einem neuen Terminal die Umgebung wieder mit `. build/venv/bin/activate` einschalten.

## Platinen

| Datei in [`Platine`](Platine) | Aufgabe |
|---|---|
| `schalterplatine_v23.kicad_pcb` | vordere Platine mit Schaltern, Poti und Schaltung, mit KiCad zu öffnen |
| `buchsenplatine_v23.kicad_pcb` | hintere Platine mit allen Buchsen und dem Brummschutz |
| `platine_erzeugen.py` | erzeugt beide Platinen und ihre Bestückungsdateien (CPL) |
| `platine_bild.py` | zeichnet das Bild einer Platine |
| `schaltplan_bild.py` | zeichnet den Schaltplan |

### Platinen neu erzeugen

```bash
# In den Hauptordner des Projekts wechseln, egal in welchem Unterordner man gerade ist
cd "$(git rev-parse --show-toplevel)"
for P in schalter buchsen; do
  mkdir -p build/$P/gerber && cd build/$P
  python3 ../../2_Quelldateien/Platine/platine_erzeugen.py $P
  kicad-cli pcb export gerbers -o gerber/ --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts ${P}platine_v23.kicad_pcb
  kicad-cli pcb export drill -o gerber/ --format excellon --excellon-separate-th ${P}platine_v23.kicad_pcb
  cd ../..
done
```

In `build/schalter` und `build/buchsen` liegen danach je die KiCad-Platine, `bestueckung_cpl_v23.csv`, der Prüfbericht (`…_drc.rpt`) und die Gerber-Dateien. Alle Dateien aus `gerber` außer `.gbrjob` als `gerber_v23.zip` packen und mit der CPL in den passenden Ordner unter `1_Bestellung/JLCPCB` legen. Platine, ZIP und CPL gehören immer zusammen, sonst meldet der [Test der Bestelldaten](../5_Tests/README.md) einen Fehler.

Nach Änderungen an Bauteilen sucht `--suche` neue Leiterbahnen, das dauert mehrere Minuten. `platine_bild.py <platine> <bild.png>` erzeugt das Bild einer Platine, `schaltplan_bild.py <bild.svg>` den Schaltplan.

## Gehäuse

| Datei in [`Gehaeuse`](Gehaeuse) | Aufgabe |
|---|---|
| `box_komplett.step` | die ganze Box mit allen Teilen |
| `gehaeuse.stl`, `deckel.stl` | Gehäuse mit Abstandshaltern und Deckel, nur zum Ansehen und für die Tests |
| `beschriftung/` | Aufdruck aller Seiten als Vektorgrafik, rechts die Kurzanleitung |
| `platine_lesen.py` | schreibt die Bauteilpositionen beider Platinen als JSON für die anderen Programme |
| `gehaeuse_modell.py` | erzeugt das 3D-Modell (STEP, STL) und meldet Kollisionen. Alle Maße des Gehäuses stehen hier |
| `zeichnung.py` | zeichnet aus dem Modell die Fertigungszeichnungen und die Druckvorlage |
| `beschriftung.py` | zeichnet die Beschriftung und die Bilder von Front und Gehäuse |
| `modelle_laden.sh` | lädt die 3D-Modelle der Hersteller. Sie gehören Neutrik und liegen deshalb nicht im Repository |
| `ansicht_bauen.py`, `ansicht.html` | drehbare 3D-Ansicht im Browser |

### Gehäuse neu erzeugen

```bash
# In den Hauptordner des Projekts wechseln, egal in welchem Unterordner man gerade ist
cd "$(git rev-parse --show-toplevel)"
P=2_Quelldateien/Platine
mkdir -p build/beschriftung
python3 2_Quelldateien/Gehaeuse/platine_lesen.py $P/schalterplatine_v23.kicad_pcb $P/buchsenplatine_v23.kicad_pcb build/platine.json
python3 2_Quelldateien/Gehaeuse/gehaeuse_modell.py build/platine.json build/gehaeuse
python3 2_Quelldateien/Gehaeuse/zeichnung.py build/platine.json 1_Bestellung/JLCCNC
python3 2_Quelldateien/Gehaeuse/beschriftung.py build/beschriftung
```

Danach `gehaeuse.step` und `deckel.step` nach `1_Bestellung/JLCCNC` kopieren, die STL-Dateien und `box_komplett.step` nach `2_Quelldateien/Gehaeuse`, die Beschriftung nach `2_Quelldateien/Gehaeuse/beschriftung`.

3D-Ansicht mit den Originalmodellen. Danach `build/ansicht.html` öffnen, sie lädt `modell.js` aus demselben Ordner und braucht Internet:

```bash
# In den Hauptordner des Projekts wechseln, egal in welchem Unterordner man gerade ist
cd "$(git rev-parse --show-toplevel)"
sh 2_Quelldateien/Gehaeuse/modelle_laden.sh build/modelle
python3 2_Quelldateien/Gehaeuse/ansicht_bauen.py build/platine.json 4_Bilder build/modelle build/modell.js
cp 2_Quelldateien/Gehaeuse/ansicht.html build/
```
