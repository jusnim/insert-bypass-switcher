# Bestellung

> **V23 noch nicht bestellen.** Vorher müssen die [offenen Punkte](../README.md#offen) geklärt sein, vor allem die Antwort von JLCPCB zu den Buchsen am Platinenrand.

Alles für eine Box, also einen Mono-Kanal. Für jeden Händler mit fertigen Dateien gibt es einen Ordner.

| Wo | Was | Dateien |
|---|---|---|
| [JLCPCB](https://jlcpcb.com) | zwei Platinen, fertig bestückt, auch mit allen Buchsen | [`JLCPCB`](JLCPCB) |
| [JLCCNC](https://jlccnc.com) | Gehäuse und Deckel aus Aluminiumblech, gebogen, schwarz beschichtet und bedruckt | [`JLCCNC`](JLCCNC) |
| [Mouser](https://www.mouser.de) | Folienkabel, Drehknopf, Schrauben der Buchsen | [`einkaufsliste.csv`](Mouser/einkaufsliste.csv) |
| Schraubenhändler, Baumarkt | übrige Schrauben | [Liste unten](#weitere-teile-pro-box) |

Mouser ist ein Vorschlag. Andere Händler gehen auch, wichtig ist die genaue Typbezeichnung.

## Platinen bei JLCPCB

Es sind **zwei getrennte Bestellungen**, jede mit eigenen Dateien. Sie können zusammen verschickt werden.

| Platine | Größe | Darauf | Dateien |
|---|---|---|---|
| Schalterplatine | 90 × 64 mm | Schalter, Poti, Widerstände, Elkos, Schutzdioden | [`Schalterplatine`](JLCPCB/Schalterplatine) |
| Buchsenplatine | 90 × 64 mm | alle sechs Buchsen, Brummschutz | [`Buchsenplatine`](JLCPCB/Buchsenplatine) |

1. **Zuerst beim Support von JLCPCB nachfragen** (nur einmal nötig):

   > My board has through-hole connectors (Neutrik NCJ6FI-H C368484, NC3MAH C5154126, NMJ6HFD2-AU C368491) whose bodies overhang the board edge by up to 9 mm. Can you assemble this with Economic PCBA, single-sided, without edge rails? Are the nuts and washers of C368491 delivered with the boards?

2. **Lagerbestand prüfen.** Knapp waren am 30.12.2026: C2921532 (Schalter, 4 pro Box, 26 Stück), C368484 (Kombibuchse, 2 pro Box, 30 Stück), C368491 (Klinkenbuchse, 2 pro Box, 87 Stück) und C18213420 (Poti, 1 pro Box, 105 Stück). Außerdem C5154126 (XLR), C596731 (Kabelstecker, 4 pro Box), C344075 (Elkos), C136889 (R1, R2) und C17887 (R18, R19) prüfen. Andere Schalter und Buchsen passen nicht auf die Platinen.
3. `gerber_v23.zip` der Platine hochladen, nicht entpacken. Einstellungen: 2 Lagen, FR-4, **1,6 mm dick**, 1 oz Kupfer. Farbe **grün**, Oberfläche HASL bleifrei (ENIG geht auch). Andere Farben schränken die Bestückung „Economic“ ein.
4. Zuerst die kleinste Menge bestellen. Bestückung **„Economic“** und **Oberseite (Top Side)** wählen, dann `stueckliste_bom_v23.csv` und `bestueckung_cpl_v23.csv` aus demselben Ordner hochladen. **Keinen automatisch vorgeschlagenen Ersatz annehmen.**
5. In der Vorschau prüfen. Passt etwas nicht, das Teil in der Vorschau drehen und nicht so bestellen.
   - **Schalterplatine:** Plus bei C2 und C3 links, bei C4 und C5 unten. Schalter und Poti liegen in ihren Rechtecken, die drei Stifte des Potis unten. Beide Kabelstecker öffnen sich nach oben zu ihrem Schlitz.
   - **Buchsenplatine:** Der Strich von D1 bis D4 passt zur Markierung auf der Platine. Die Kombibuchsen zeigen nach oben, die XLR- und Klinkenbuchsen nach unten, jeweils über den Rand hinaus. Beide Kabelstecker öffnen sich nach oben zu ihrem Schlitz.

## Gehäuse bei JLCCNC

Zwei Teile, siehe [Gehäuse](../3_Dokumentation/4_Gehaeuse.md). Unter „Sheet Metal Fabrication“ bestellen. JLCCNC prüft die Dateien, bezahlt wird erst danach.

| Datei | Wofür |
|---|---|
| [`gehaeuse.step`](JLCCNC/gehaeuse.step), [`deckel.step`](JLCCNC/deckel.step) | die beiden Blechteile, je ein Stück pro Box |
| [`zeichnung_gehaeuse.pdf`](JLCCNC/zeichnung_gehaeuse.pdf), [`zeichnung_deckel.pdf`](JLCCNC/zeichnung_deckel.pdf) | Zeichnungen auf Englisch mit allen Löchern, Gewinden und Hinweisen |
| [`aufdruck.pdf`](JLCCNC/aufdruck.pdf) | Aufdruck in Originalgröße, vier Farben |

1. **Vor dem Bestellen:** `zeichnung_gehaeuse.pdf` mit 100 % drucken, Kontrollstrecke nachmessen und die bestückte Buchsenplatine auf die Löcher legen. Ein Testgehäuse gibt es nicht, deshalb ist das die letzte Kontrolle.
2. Beide STEP-Dateien hochladen, dazu die passende Zeichnung und den Aufdruck. Material **5052**, Dicke **2 mm**, Pulverbeschichtung **schwarz matt**, Siebdruck, Gewinde und Einpressteile auswählen.
3. In das Bemerkungsfeld kopieren:

   > Please confirm before production: (1) 4 blind self-clinching standoffs M2.5, 10 mm clear height inside, flush outside, body diameter max. 5 mm. (2) 4-colour print on black according to aufdruck.pdf (5 sides, smallest text 2 mm). (3) No coating on the areas listed in the drawing notes. (4) Minimum flange length and hole distances are OK for 2 mm.

4. **Erst bezahlen, wenn alle vier Punkte bestätigt sind.** Laut Website presst JLCCNC [Teile ab M2,5 ein](https://jlccnc.com/help/article/materials-supported-in-sheet-metal-fabrication) und bietet [Pulverbeschichtung und Siebdruck](https://jlccnc.com/capabilities/sheet-metal-fabrication) an. Den Preis und die vier Farben nennt erst das Angebot.

Lehnt JLCCNC den Farbdruck ab, einfarbig weiß drucken lassen. Die Box funktioniert genauso.

## Weitere Teile (pro Box)

| Anzahl | Teil | Typ | Wo |
|---|---|---|---|
| 2 | Folienkabel zwischen den Platinen | Würth **687616100002**: 16 Adern, Raster 0,5 mm, 100 mm lang, Kontakte an beiden Enden auf derselben Seite („Type 1“) | Mouser, sonst [RS](https://at.rs-online.com/web/p/flachbandkabel/1222625) |
| 1 | Drehknopf für FINE | Same Sky **SPK-010A**, schwarz mit weißem Strich | Mouser |
| 8 | Schraube für die Kombi- und XLR-Buchsen | Blechschraube 2,9 × 8 mm, Linsenkopf (kein Senkkopf), zum Beispiel Neutrik A-SCREW-1-8. Keine M3-Schraube | Mouser |
| 2 | Mutter für die Klinkenbuchsen | nur nötig, wenn JLCPCB sie nicht mitliefert: Neutrik NRJ-NUT-B, [15 mm Schlüsselweite, 4,75 mm hoch](https://onlinecomponents.com/en/productdetail/neutrik/nrjnutb-11967720.html) wie das Original. Neutrik nennt sie nur für die Reihe NRJ, vorher anprobieren | Mouser |
| 4 | Schraube für die Platine | M2,5 × 5 mm, Linsen- oder Zylinderkopf, kein Senkkopf | Schraubenhändler oder Baumarkt |
| 5 | Schraube für den Deckel | M2,5 × 5 mm, Linsen- oder Zylinderkopf, kein Senkkopf. **Nicht länger** | Schraubenhändler oder Baumarkt |

- Ob Mouser das Folienkabel führt, ist noch nicht bestätigt. RS führt es.
- **Kein Kabel vom „Type 2“ nehmen.** Dort liegen die Kontakte an den Enden auf verschiedenen Seiten, dann bleibt die Box stumm.
- JLCPCB hat keinen Drehknopf auf Lager und legt lose Teile nicht bei.

Nach der Lieferung geht es mit [Elkos prüfen](../3_Dokumentation/7_Nachbauen.md#2-elkos-prüfen) weiter.
