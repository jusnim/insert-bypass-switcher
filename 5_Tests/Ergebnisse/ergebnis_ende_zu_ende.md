# Ende-zu-Ende-Test: die Box am Rechner bauen und benutzen

Der Test tut so, als würde jemand die Box mit den Dateien aus diesem Projekt bestellen, zusammenbauen und anschließen. Jede Stufe arbeitet nur mit dem Ergebnis der vorigen. Die KiCad-Datei, der Schaltplan und die Programme zum Erzeugen werden nicht benutzt. Ein Fehler dort kann sich also nicht selbst bestätigen.

**Ergebnis am 30.12.2026: 144 Prüfungen, 0 Fehler. Alle 21 absichtlich eingebauten Fehler wurden in der richtigen Stufe gefunden.** Das ist eine Rechnung. Eine Messung am echten Aufbau ersetzt sie nicht.

| Stufe | Was passiert | Ergebnis |
|---|---|---|
| 1 Fertigen | Aus Gerber- und Bohrdateien entsteht das Kupfer beider Platinen als Bild. Geprüft wird, welche Flächen verbunden sind | alle Leitungen vollständig, kein Kurzschluss |
| 2 Bestücken | Jedes Teil wird nach Stückliste und Positionsdatei aufgesetzt. Der Wert kommt von der Bestellnummer | 44 Teile samt Buchsen, 199 Anschlüsse und Zapfen sitzen, Polung stimmt |
| 3 Verbinden | Der Test liest den Aufdruck beider Platinen, steckt die zwei Folienkabel nach Anleitung und verfolgt jede Ader | alle 32 Adern haben Kontakt, alle Buchsen richtig, zwei getrennte Massen |
| 4 Gehäuse | Beide Platinen mit allen Buchsen werden in das 3D-Modell der Blechteile gesetzt | Löcher, Hebel, Knopf und Stecker passen. Jede Aufschrift stimmt mit der Funktion überein |
| 5 Messen | Die Multimeter-Tabelle der README wird Zeile für Zeile nachgemessen | alle 14 Zeilen stimmen |
| 6 Benutzen | 18 typische Aufbauten mit künstlicher Sprache, Musik und Gleitton, dazu Brummen, alle 16 Schalterstellungen und ein Unfall mit 48 V | siehe unten |
| 7 Gegenprobe | 21 eingebaute Fehler, zum Beispiel eine fehlende Leiterbahn, ein verdrehter Elko, ein falsches Folienkabel oder ein gespiegeltes Gehäuse | alle gefunden |

## Was beim Benutzen herauskam

- **Lautstärke:** Mit FINE lässt sich WET an Mikrofoneingängen auf 0,1 dB genau so laut stellen wie DRY. Von Line zu Line bleibt WET ganz rechts bis zu 0,9 dB leiser, das ist kaum hörbar.
- **Klang:** Zwischen 40 Hz und 16 kHz weicht der Pegel höchstens 0,8 dB ab. Die Polung bleibt überall gleich.
- **Brummen:** Bei 1 mV Störspannung zwischen den Geräten liegt es mindestens 48 dB unter dem Ton, beim Mikrofon mit Interface über 80 dB.
- **Stille:** Mit SEND OFF ist WET still. In allen 16 Stellungen kommt nur das an, was die Aufschrift sagt.
- **48 V versehentlich an SEND oder OUTPUT:** Bei einem Kurzschluss bekommt das Gerät an INPUT kurz bis zu −19 V statt −48 V, mit ungünstigen Schutzdioden bis −21 V (siehe [Schaltungstest](ergebnis_schaltung.md)). Nach dem Entladen laut Anleitung ist die Spannung weg, und die Box arbeitet wie vorher. Ohne Entladen bekäme das nächste Gerät einen Stoß von etwa 31 V.

## Zum Anhören

Mit `--wav=build` schreibt der Test drei Dateien nach `build/`: `mikrofon_quelle.wav`, `mikrofon_dry.wav` und `mikrofon_wet.wav`: Mikrofon an INPUT, Interface zwischen SEND und RETURN. DRY und WET sollen gleich klingen. Zuerst kommt künstliche Sprache, dann ein Akkord und ein Gleitton. Den Kopfhörer vorher leise stellen.

## Starten

```bash
python3 5_Tests/Skripte/ende_zu_ende_testen.py . --wav=build
```

Nötig ist nur Python 3 mit numpy, die Dauer liegt bei etwa einer Minute. In `5_Tests/Skripte/ende_zu_ende_daten.json` stehen Werte und Maße der Bauteile mit Quelle.

## Was der Test nicht zeigt

- Die angeschlossenen Geräte sind vereinfacht: feste Innenwiderstände, keine eigene Verzerrung, keine Verzögerung.
- Ob sich alle Teile nacheinander einsetzen lassen, prüft `einbau_testen.py`. Hier zählt nur die fertige Lage, die Buchsen sind einfache Quader und Zylinder.
- Lötfehler, Funkstörungen, Knacken beim Umschalten und das Rauschen echter Kontakte.
- Ob die Angaben in Datenblättern und Bauteil-Bibliothek stimmen.
