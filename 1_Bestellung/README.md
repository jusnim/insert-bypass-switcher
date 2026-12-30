# Bestellung

Alles für eine Box, also einen Mono-Kanal. Für jeden Händler mit fertigen Dateien gibt es einen Ordner.

| Wo | Was | Dateien |
|---|---|---|
| [JLCPCB](https://jlcpcb.com) | Platine, bestückt mit allen Widerständen, Kondensatoren, Dioden, Schaltern und dem Poti | [`JLCPCB`](JLCPCB) |
| [JLCCNC](https://jlccnc.com) | Gehäuse und Deckel aus Aluminiumblech, gebogen, schwarz beschichtet und bedruckt | [`JLCCNC`](JLCCNC) |
| [Mouser](https://www.mouser.de) | alle Buchsen, Drehknopf, Schrauben der Kombibuchsen | [`einkaufsliste.csv`](Mouser/einkaufsliste.csv) |
| Schraubenhändler, Baumarkt | übrige Schrauben, Muttern, Litze, Kleber | [Liste unten](#weitere-teile-pro-box) |

Mouser ist ein Vorschlag. Andere Händler gehen auch, wichtig ist die genaue Typbezeichnung. Nur bei Thomann bekommt man nicht alles, dort fehlt die Klinkenbuchse NMJ6HFD2 (Stand 30.12.2026).

## Platine bei JLCPCB

JLCPCB bestückt alles, was auf dieser Platine sitzt. Die Buchsen sitzen im Gehäuse und werden mit Kabeln angelötet, siehe auch [Weniger löten](../3_Dokumentation/6_Alternativen.md#weniger-löten).

1. **Lagerbestand prüfen:** C2921532 (Schalter Nidec ATE2D-2M3-10-Z, vier pro Platine, am 30.12.2026 waren es 26), C18213420 (Poti CTR R09542N0, eins pro Platine, 105), C344075 (Elkos C2 bis C5), C136889 (R1, R2) und C17887 (R18, R19). Andere Schalter passen nicht auf die Platine.
2. [`gerber_v22.zip`](JLCPCB/gerber_v22.zip) hochladen, nicht entpacken. Einstellungen: 2 Lagen, 54 × 64 mm, FR-4, **1,6 mm dick**, 1 oz Kupfer. Farbe **grün**, Oberfläche HASL bleifrei (ENIG geht auch). Andere Farben schränken die Bestückung „Economic“ ein. Bietet JLCPCB Randstreifen oder Passlöcher an, „Added by JLCPCB“ wählen und Randstreifen später abbrechen.
3. Zuerst die kleinste Menge bestellen. Als Bestückung „Economic“ wählen, für „Standard“ ist die Platine zu klein.
4. Bestückung der **Oberseite (Top Side)** wählen, dann [`stueckliste_bom_v22.csv`](JLCPCB/stueckliste_bom_v22.csv) und [`bestueckung_cpl_v22.csv`](JLCPCB/bestueckung_cpl_v22.csv) hochladen. **Keinen automatisch vorgeschlagenen Ersatz annehmen.**
5. In der Vorschau prüfen: Strich von D1 bis D4 und Plus von C2 bis C5 müssen zur Markierung auf der Platine passen: Plus bei C2 und C3 links, bei C4 und C5 unten. Schalter und Poti müssen in ihren Rechtecken liegen, die drei Stifte des Potis unten. Passt etwas nicht, das Teil in der Vorschau drehen und nicht so bestellen.

## Gehäuse bei JLCCNC

Zwei Teile, siehe [Gehäuse](../3_Dokumentation/4_Gehaeuse.md). Unter „Sheet Metal Fabrication“ bestellen. JLCCNC prüft die Dateien, bezahlt wird erst danach.

| Datei | Wofür |
|---|---|
| [`gehaeuse.step`](JLCCNC/gehaeuse.step), [`deckel.step`](JLCCNC/deckel.step) | die beiden Blechteile, je ein Stück pro Box |
| [`zeichnung_gehaeuse.pdf`](JLCCNC/zeichnung_gehaeuse.pdf), [`zeichnung_deckel.pdf`](JLCCNC/zeichnung_deckel.pdf) | Zeichnungen auf Englisch mit allen Löchern, Gewinden und Hinweisen |
| [`aufdruck.pdf`](JLCCNC/aufdruck.pdf) | Aufdruck in Originalgröße, vier Farben |

1. **Vor dem Bestellen:** `zeichnung_gehaeuse.pdf` mit 100 % drucken, Kontrollstrecke nachmessen und die echten Buchsen auf die Löcher legen. Ein Testgehäuse gibt es nicht, deshalb ist das die letzte Kontrolle.
2. Beide STEP-Dateien hochladen, dazu die passende Zeichnung und den Aufdruck. Material **5052**, Dicke **2 mm**, Pulverbeschichtung **schwarz matt**, Siebdruck, Gewinde und Einpressteile auswählen.
3. In das Bemerkungsfeld kopieren:

   > Please confirm before production: (1) 4 blind self-clinching standoffs M2.5, 10 mm clear height inside, flush outside, body diameter max. 5 mm. (2) 4-colour print on black according to aufdruck.pdf (5 sides, smallest text 2 mm). (3) No coating on the areas listed in the drawing notes. (4) Minimum flange length and hole distances are OK for 2 mm.

4. **Erst bezahlen, wenn alle vier Punkte bestätigt sind.** Laut Website presst JLCCNC [Teile ab M2,5 ein](https://jlccnc.com/help/article/materials-supported-in-sheet-metal-fabrication) und bietet [Pulverbeschichtung und Siebdruck](https://jlccnc.com/capabilities/sheet-metal-fabrication) an. Den Preis und die vier Farben nennt erst das Angebot.

Lehnt JLCCNC den Farbdruck ab, einfarbig weiß drucken lassen. Die Box funktioniert genauso.

## Weitere Teile (pro Box)

| Anzahl | Teil | Typ | Wo |
|---|---|---|---|
| 1 | Drehknopf für FINE | Same Sky **SPK-010A**, schwarz mit weißem Strich | Mouser |
| 2 | Kombibuchse für INPUT und RETURN | Neutrik NCJ6FI-S | Mouser |
| 2 | XLR-Buchse für SEND und OUTPUT | Neutrik NC3MD-L-1 | Mouser |
| 2 | Klinkenbuchse für SEND und OUTPUT | Neutrik NMJ6HFD2, vorne ganz aus Kunststoff. Keine mit Metallring, [Grund](../3_Dokumentation/2_Schaltung.md#anschlüsse) | Mouser |
| 4 | Schraube für die Kombibuchsen | Blechschraube 2,9 × 8 mm, Linsenkopf (kein Senkkopf), zum Beispiel Neutrik A-SCREW-1-8. Keine M3-Schraube | Mouser |
| 4 + 4 | Schraube und Mutter für die XLR-Buchsen | M3 × 8 mm Senkkopf, Mutter M3. Nicht länger | Schraubenhändler oder Baumarkt |
| 4 | Schraube für die Platine | M2,5 × 5 mm, Linsen- oder Zylinderkopf, kein Senkkopf | Schraubenhändler oder Baumarkt |
| 5 | Schraube für den Deckel | M2,5 × 5 mm, Linsen- oder Zylinderkopf, kein Senkkopf. **Nicht länger**, sonst stößt die rechte an C2 und C3 | Schraubenhändler oder Baumarkt |
| – | Kleinteile | Litze 0,25 bis 0,5 mm², etwa 3 m. Schrumpfschlauch. Zweikomponenten-Epoxid | Elektronikhändler oder Baumarkt |

- Die Muttern der Klinkenbuchsen liegen bei. Beim Auspacken prüfen, ob auch die Scheiben dabei sind.
- Die NMJ6HFD2-AU mit vergoldeten Kontakten passt auch.
- JLCPCB hat keinen Drehknopf auf Lager und legt lose Teile nicht bei.

Nach der Lieferung geht es mit [Elkos prüfen](../3_Dokumentation/7_Nachbauen.md#2-elkos-prüfen) weiter.
