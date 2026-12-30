# Bestellung

Alles für eine Box, also einen Mono-Kanal. Für jeden Händler mit fertigen Dateien gibt es einen Ordner.

| Wo | Was | Dateien |
|---|---|---|
| [JLCPCB](https://jlcpcb.com) | Platine, bestückt mit allen Widerständen, Kondensatoren, Dioden, Schaltern und dem Poti | [`JLCPCB`](JLCPCB) |
| [JLC3DP](https://jlc3dp.com) | Testgehäuse und Deckel, [im selben Warenkorb wie die Platine](https://jlc3dp.com/help/article/How-to-combine-orders-for-JLC3DP-and-JLCPCB-products) | [`JLC3DP`](JLC3DP) |
| [Mouser](https://www.mouser.de) | Drehknopf, Klinkenbuchsen, Schrauben der Kombibuchsen | [`einkaufsliste.csv`](Mouser/einkaufsliste.csv) |
| [Thomann](https://www.thomann.de) | Kombi- und XLR-Buchsen | [`einkaufsliste.csv`](Thomann/einkaufsliste.csv) |
| Schraubenhändler, Baumarkt | übrige Schrauben, Muttern, Litze, Kleber | [Liste unten](#weitere-teile-pro-box) |

Mouser und Thomann sind Vorschläge. Andere Händler gehen auch, wichtig ist die genaue Typbezeichnung.

## Platine bei JLCPCB

JLCPCB bestückt alles außer den Buchsen.

1. **Lagerbestand prüfen:** C2921532 (Schalter Nidec ATE2D-2M3-10-Z, vier pro Platine, am 30.12.2026 waren es 26), C18213420 (Poti CTR R09542N0, eins pro Platine, 105), C344075 (Elkos C2 bis C5), C136889 (R1, R2) und C17887 (R18, R19). Andere Schalter passen nicht auf die Platine.
2. [`gerber_v22.zip`](JLCPCB/gerber_v22.zip) hochladen, nicht entpacken. Einstellungen: 2 Lagen, 54 × 64 mm, FR-4, **1,6 mm dick**, 1 oz Kupfer. Farbe **grün**, Oberfläche HASL bleifrei (ENIG geht auch). Andere Farben schränken die Bestückung „Economic“ ein. Bietet JLCPCB Randstreifen oder Passlöcher an, „Added by JLCPCB“ wählen und Randstreifen später abbrechen.
3. Zuerst die kleinste Menge bestellen. Als Bestückung „Economic“ wählen, für „Standard“ ist die Platine zu klein.
4. Bestückung der **Oberseite (Top Side)** wählen, dann [`stueckliste_bom_v22.csv`](JLCPCB/stueckliste_bom_v22.csv) und [`bestueckung_cpl_v22.csv`](JLCPCB/bestueckung_cpl_v22.csv) hochladen. **Keinen automatisch vorgeschlagenen Ersatz annehmen.**
5. In der Vorschau prüfen: Strich von D1 bis D4 und Plus von C2 bis C5 müssen zur Markierung auf der Platine passen: Plus bei C2 und C3 links, bei C4 und C5 unten. Schalter und Poti müssen in ihren Rechtecken liegen, die drei Stifte des Potis unten. Passt etwas nicht, das Teil in der Vorschau drehen und nicht so bestellen.

## Testgehäuse bei JLC3DP

[`gehaeuse.stl`](JLC3DP/gehaeuse.stl) und [`deckel.stl`](JLC3DP/deckel.stl) hochladen, Einheit mm, je ein Stück pro Box. Material Nylon (PA12, MJF oder SLS), kein sprödes Harz, weil sich die Schrauben ihr Gewinde selbst schneiden. Kosten etwa 13 $, geschätzt, ohne Versand.

Das endgültige Metallgehäuse erst bestellen, wenn im Testgehäuse alles passt, siehe [Gehäuse](../3_Dokumentation/4_Gehaeuse.md).

## Weitere Teile (pro Box)

| Anzahl | Teil | Typ | Wo |
|---|---|---|---|
| 1 | Drehknopf für FINE | Same Sky **SPK-010A**, schwarz mit weißem Strich, 11 × 13,5 mm | Mouser |
| 2 | Kombibuchse für INPUT und RETURN | Neutrik NCJ6FI-S | Thomann |
| 2 | XLR-Buchse für SEND und OUTPUT | Neutrik NC3MD-L-1 | Thomann |
| 2 | Klinkenbuchse für SEND und OUTPUT | Neutrik NMJ6HFD2, vorne ganz aus Kunststoff. SEND darf das Metallgehäuse nicht berühren, deshalb keine Buchse mit Metallring nehmen | Mouser |
| 4 | Schraube für die Kombibuchsen | Blechschraube 2,9 × 8 mm, Linsenkopf (kein Senkkopf), zum Beispiel Neutrik A-SCREW-1-8. Keine M3-Schraube | Mouser |
| 4 + 4 | Schraube und Mutter für die XLR-Buchsen | M3 × 8 mm Senkkopf, Mutter M3. Nicht länger | Schraubenhändler oder Baumarkt |
| 4 | Schraube für die Platine | M2,5 × 6 mm, Linsen- oder Zylinderkopf, kein Senkkopf | Schraubenhändler oder Baumarkt |
| 2 | Schraube für den Deckel | M2,5 × 6 mm, Linsen- oder Zylinderkopf, kein Senkkopf | Schraubenhändler oder Baumarkt |
| – | Kleinteile | Litze 0,25 bis 0,5 mm², etwa 3 m. Schrumpfschlauch. Kleber für Nylon, zum Beispiel Zweikomponenten-Epoxid | Elektronikhändler oder Baumarkt |

- Die Muttern der Klinkenbuchsen liegen bei. Beim Auspacken prüfen, ob auch die Scheiben dabei sind.
- Die NMJ6HFD2-AU mit vergoldeten Kontakten passt auch.
- JLCPCB hat keinen Drehknopf auf Lager und legt lose Teile nicht bei.

Nach der Lieferung geht es mit [Elkos prüfen](../README.md#2-elkos-prüfen) weiter.
