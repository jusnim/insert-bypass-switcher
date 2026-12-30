# Umbauplan V22

> **Für ausführende Agenten:** superpowers:subagent-driven-development oder superpowers:executing-plans verwenden, Aufgabe für Aufgabe. Die Kästchen zeigen den Fortschritt.

**Status:** abgeschlossen am 30.12.2026, siehe „Abweichungen“ am Ende.

**Ziel:** V21 zu V22 umbauen: FINE als einfaches Poti quer zwischen Pin 2 und Pin 3, damit im WET-Weg möglichst wenig Brummen übrig bleibt.

**Vorgehen:** Zuerst beschreibt der Schaltungstest, was V22 können muss. Dann wird die Platine im Generator geändert, danach folgen Bestelldaten, Gehäuse, Ansicht und Dokumentation. V21 bleibt über die Git-Historie erhalten.

**Werkzeuge:** KiCad 7 (`pcbnew`, `kicad-cli`), Python mit numpy, ngspice, cadquery.

**Grundlage:** [Konzept V22](7_Konzept_V22.md), freigegeben am 30.12.2026.

## Feste Vorgaben

- Passiv, kein zusätzlicher Schalter, Front und Gehäuse wie V21 (60 × 70 × 68 mm, Platine 54 × 64 mm).
- FINE: 5 kΩ logarithmisch, 9-mm-Bauform, Achse an derselben Stelle wie bisher.
- COARSE −20 dB: R1 und R2 je 10 kΩ. Neu 2 × 150 Ω (1206) und 3 Ω. R3 und R5 entfallen.
- C2 bis C5: 22 µF, 63 V, paarweise auf 2 % gleich.
- Skala FINE: „−40 dB“ links, „−2 dB“ rechts.
- DRY, SEND, Ground Loop Breaker und 48-V-Schutz bleiben wie in V21.
- Gearbeitet wird auf dem Branch `v22`. Auf `main` kommt nur, was ausdrücklich freigegeben ist.

## Netze der neuen Teile

| Teil | Von | Nach |
|---|---|---|
| R1, R2 (10 kΩ) | RTN2, RTN3 | B2, B3 (wie bisher) |
| R18 (150 Ω) | A2 | RO2 |
| R19 (150 Ω) | A3 | RO3 |
| RV1 Stift 1 (linkes Ende) | FN | |
| RV1 Stift 2 (Schleifer) und Stift 3 | RO2 | |
| R20 (3 Ω) | FN | RO3 |

Stift 3 liegt mit am Schleifer. Verliert der Schleifer kurz den Kontakt, bleiben 5 kΩ statt einer offenen Leitung.

## Worauf besonders zu achten ist

1. **Poti falsch herum angeschlossen:** FINE muss nach rechts lauter werden (Aufgabe 1, Prüfung „FINE steigt“).
2. **Pedal mit Mono-Klinke an RETURN:** darf bei COARSE −20 dB höchstens 10 µV Brummrest machen (Aufgabe 1).
3. **Sehr lauter Line-Pegel, FINE ganz links:** die 150-Ω-Widerstände dürfen nicht überlasten (Aufgabe 2).
4. **48 V an RETURN oder OUTPUT:** Spitzen an den Geräten dürfen nicht höher sein als bei V21 (Aufgabe 2).
5. **Elkos versehentlich mitbestellt:** Die Stückliste darf C2 bis C5 nicht enthalten, sonst sind sie ungepaart (Aufgabe 4).

---

### Aufgabe 0: Entscheidungen und Steckbrett (macht der Mensch)

- [ ] **Entfallen, nichts gekauft:** Aufbau: Line-Quelle, je Leitung 150 Ω, 5 kΩ log quer, Mikrofoneingang. Für COARSE −20 dB zusätzlich 10 kΩ je Leitung.
- [ ] **Offen bis zum ersten Aufbau:** Nach Gehör prüfen, ob FINE fein genug regelt, besonders zwischen −10 und −20 dB. **Wenn nicht, hier stoppen** und V21 mit ausgesuchten Teilen bauen.
- [x] Poti festlegen: Typ mit Datenblatt und Lieferbarkeit. Ist 5 kΩ log nicht zu bekommen, 10 kΩ log nehmen; dann ändern sich die Skala rechts auf −1,7 dB und die Sollwerte in Aufgabe 1.
- [x] Belastbarkeit des Potis im Datenblatt nachsehen: Bei +20 dBu, COARSE 0 dB und FINE weit links fallen bis zu etwa 29 mW am Poti ab, bei üblichem Pegel (+4 dBu) unter 1 mW. Kleine 9-mm-Potis sind oft nur für 25 bis 50 mW angegeben, logarithmische eher für weniger.
- [x] Elkos festlegen: gepolt und selbst gepaart (Vorgabe dieses Plans) oder bipolar. Bipolar braucht mehr Platz und eine Änderung an Aufgabe 3.

### Aufgabe 1: Schaltungstest beschreibt V22

**Dateien:** Ändern `5_Tests/schaltung_testen.py`

**Liefert:** `parts(st, fine, v, skip)` mit einem Poti `RV` statt `RVa`/`RVb`, Kennlinie `taper(k)`: 0 bis 50 % Drehung linear auf 15 % des Werts, danach linear auf 100 %. `POT=5000`.

- [x] Prüfungen eintragen (Mikrofoneingang an OUTPUT, 1 kHz):

| Prüfung | Soll |
|---|---|
| COARSE 0 dB, FINE 0 / 25 / 50 / 100 % | −43,7 / −7,5 / −5,0 / −2,0 dB, je ±0,5 dB |
| COARSE −20 dB, FINE 25 / 50 / 100 % | −36,0 / −31,0 / −21,9 dB, je ±0,5 dB |
| FINE steigt | Pegel nimmt in 5-%-Schritten nie ab |
| Last an RETURN | COARSE 0 dB mindestens 300 Ω, −20 dB mindestens 20 kΩ |
| Brummen, symmetrisch, 1 mV | ungünstigste Stellung unter 5 µV (0 dB) und unter 1 µV (−20 dB) |
| Brummen, Pedal 1 kΩ Mono, COARSE −20 dB | unter 10 µV |
| DRY | −1,1 dB ±0,2 dB bei SEND ON |

- [x] Toleranzen: Poti ±20 %, C2 bis C5 ±2 %, R1, R2, R18, R19 ±0,1 %, übrige Widerstände ±1 %.
- [x] Mit der V21-Platine starten. Erwartet: Abbruch oder FEHLER, weil R18 bis R20 fehlen.
- [x] Committen.

**Ergebnis (30.12.2026), gerechnet mit der V22-Schaltung auf einer Prüfplatine:** alle Prüfungen bestanden. Brummrest 2,5 µV (COARSE 0 dB), 0,3 µV (−20 dB) und 6,8 µV (Pedal). Mit der V21-Platine bricht der Test wie erwartet ab. Er erkennt auch ein verkehrt herum angeschlossenes Poti und einen falsch angeschlossenen R19. Bis Aufgabe 3 gehört `ergebnis_schaltung.md` noch zu V21.

### Aufgabe 2: Schutz neu rechnen

**Dateien:** Ändern `5_Tests/schaltung_testen.py` (`fault`, `spice`), später `3_Dokumentation/5_Schutzkonzept.md`

- [x] Prüfung „Leistung R18/R19“: +20 dBu (7,75 V) an RETURN, COARSE 0 dB, FINE ganz links. Soll: unter 0,125 W je Widerstand (halbe Nennleistung von 1206).
- [x] Vorhandene 48-V-Fälle mit FINE bei 0, 50 und 100 % und beiden COARSE-Stellungen rechnen. Soll: Spitzen an INPUT und RETURN höchstens so hoch wie im V21-Bericht `5_Tests/ergebnis_schaltung.md`.
- [x] Werden die Sollwerte verfehlt: stoppen und melden, nicht die Grenze ändern.
- [x] Committen.

**Ergebnis (30.12.2026):** alle Sollwerte erreicht. R18 und R19 nehmen höchstens 44 mW auf. Die 48-V-Spitzen sind nicht höher als bei V21 (192 Simulationen). Die Beschreibung im Schutzkonzept folgt in Aufgabe 6.

### Aufgabe 3: Platine V22

**Dateien:** Ändern `4_Quelldateien/platine_erzeugen.py`; umbenennen `insert_bypass_switcher_v21.kicad_pcb` in `insert_bypass_switcher_v22.kicad_pcb`

- [x] Dateinamen und Aufdruck auf V22 stellen.
- [x] RV1 nach dem Datenblatt des gewählten Potis zeichnen: Lochbild, Haltelaschen an GND, Achse bei `E(36,21)`. Netze laut Tabelle oben.
- [x] R3 und R5 entfernen. R18, R19 und R20 (alle 1206) auf die frei gewordenen Plätze setzen. R1 und R2 auf 10 kΩ.
- [x] Netzliste `ORDER` anpassen (N2, N3 raus, FN rein) und Leiterbahnen mit `--suche` neu finden.
- [x] Aufdruck: „−2 dB“ statt „0 dB“ bei FINE, „5k LOG“ statt „2x 10k LIN“, an C2 bis C5 „PAIR“.
- [x] Prüfen: 0 offene Verbindungen. `drc.rpt` enthält nur Hinweise auf Bibliotheksnamen wie bei V21.
- [x] `python3 5_Tests/schaltung_testen.py <platine> 5_Tests/ergebnis_schaltung.md`. Erwartet: „Alle Prüfungen bestanden“.
- [x] Committen.

### Aufgabe 4: Bestelldaten

**Dateien:** `1_JLCPCB_Bestellung/` (alle drei Dateien als v22), `5_Tests/bestelldaten_testen.py`

- [x] Test ändern: C2 bis C5 dürfen **nicht** in Stückliste und CPL stehen, alle anderen SMD-Teile müssen es. Pluspol und Lage der Elkos auf der Platine weiter prüfen.
- [x] JLCPCB-Nummern suchen für 10 kΩ und 150 Ω (1206, möglichst 0,1 %) und 3 Ω (1206, 1 %). Lagerbestand und Datum notieren. Gibt es 0,1 % nicht, 1 % nehmen und Aufgabe 1 mit 1 % erneut rechnen.
- [x] Gerber mit `kicad-cli` exportieren, Stückliste und CPL erzeugen.
- [x] `python3 5_Tests/bestelldaten_testen.py <platine> 1_JLCPCB_Bestellung`. Erwartet: „alles in Ordnung“.
- [x] Committen.

### Aufgabe 5: Gehäuse, Beschriftung und Ansicht

**Dateien:** `5_Tests/gehaeuse_modell.py`, `beschriftung.py`, `bohrschablone.py`, `ansicht.html`, `6_Gehaeuse/`, `2_Bilder/`

- [x] Poti-Modell auf das einfache Poti ändern (Maße aus dem Datenblatt). Erwartet: 0 Kollisionen, auch mit den Herstellermodellen.
- [x] Achslänge, Gewinde und Knopf prüfen: Der Knopf muss wie bei V21 vor der Front sitzen.
- [x] Skala rechts „−2 dB“, Version V22 in Ansicht und Bohrschablone.
- [x] Pegelformel in `ansicht.html` auf das Querpoti umstellen. Erwartet: gleiche Werte wie Aufgabe 1, auf 1 dB genau.
- [x] Bilder, Schaltplan, STEP, STL und Bohrschablone neu erzeugen und ansehen. 3D-Ansicht aktualisieren.
- [x] Committen.

### Aufgabe 6: Dokumentation

**Dateien:** `README.md`, `3_Dokumentation/1` bis `7`

- [x] Bauteile, Pegel, Brummen und Bedienung auf V22 umschreiben. V21 mit Doppelpoti nach `6_Alternativen.md` verschieben.
- [x] Neue Anleitung in der README: Elkos messen, paaren und einlöten (Pluspol zur Buchse).
- [x] Neue Hinweise in `3_Geraete.md`: Pedale an RETURN immer mit COARSE −20 dB. An SEND isoliertes Netzteil und Stereoklinke mit offenem Ring.
- [x] Erledigte Punkte unter „Offen“ entfernen, Status im Konzept auf „umgesetzt“.
- [x] Alle Links prüfen. Erwartet: 0 kaputte.
- [x] Committen, dann vor dem Zusammenführen mit `main` fragen.

## Abweichungen vom Plan

- **Aufgabe 0:** Es wurde nichts gekauft. Statt Steckbrett wurde FINE mit den Grenzkurven des Datenblatts gerechnet und das Poti nach Datenblatt festgelegt.
- **R20 (3 Ω) und das Netz FN entfallen**, RV1 Stift 1 liegt direkt an RO3. Das Poti hat selbst bis zu 20 Ω Restwiderstand.
- **Skala:** „−26 dB“ statt „−40 dB“ links, weil nur das mit 20 Ω sicher erreicht wird.
- **R18 und R19 mit 1 %** statt 0,1 %, das ändert den Brummrest nicht messbar.
- **Aufdruck „PAIR“** an den Elkos fehlt aus Platzgründen, das Nachmessen steht in der README.
- **Lagerbestand bei JLCPCB** war auf den Seiten nicht zu sehen. Vor dem Bestellen prüfen, besonders C17917 (R18, R19) und C136889 (R1, R2).
- **Neu geprüft:** Leistung im Poti, höchstens 20 mW laut Datenblatt.
- **C2 bis C5 werden doch von JLCPCB bestückt** und danach auf der Platine nachgemessen. Der Auftraggeber möchte so viel Bestückung wie möglich. Dafür wurden auch die Schalter gewechselt: Nidec ATE2D-2M3-10-Z (C2921532) statt Multicomp Pro, mit neuem Lochbild und neuen Leiterbahnen.
- **Unabhängige Prüfung am Ende:** keine kritischen Fehler. Grenze für das Poti auf +4 dBu gesenkt, Regel für Line-Geräte an RETURN berichtigt, Reihenfolge beim Löten ergänzt, Tests um Dioden, Teilenummern und Leiterbahnen erweitert.
- **Poti nachträglich gewechselt:** CTR R09542N0 mit 10 kΩ statt Alpha mit 5 kΩ, damit JLCPCB auch das Poti bestückt. Dazu R18 und R19 300 Ω statt 150 Ω (C17887), Skala −37 und −3 dB. Ältere Zahlen in diesem Plan gelten für das Alpha.
