# Gehäuse

Das Gehäuse ist 60 × 70 × 68 mm groß (Breite × Höhe × Tiefe). INPUT und RETURN sitzen oben, SEND und OUTPUT unten, die Rückseite bleibt frei.

![Alle Seiten mit Beschriftung](../2_Bilder/gehaeuse.png)

Zuerst kommt ein Testgehäuse aus dem 3D-Drucker, danach die endgültige Version aus Aluminium. Modelle, Bohrschablone und Beschriftung liegen in [`6_Gehaeuse`](../6_Gehaeuse). Die Reihenfolge beim Einbau steht in der [README des Projekts](../README.md#3-in-das-gehäuse-einbauen).

## Bauweise

- **Test:** 3D-Druck mit 2 mm Wand, zum Beispiel bei JLC3DP für etwa 13 $ (Nylon, geschätzt, ohne Versand).
- **Endgültig:** Aluminiumblech 1,5 mm bei JLCCNC, geschätzt 25 bis 75 $ pro Stück ohne Versand und Einfuhrumsatzsteuer. Metall schirmt schwache Signale ab, vor allem von Mikrofonen.
- **Zwei Teile aus Blech:** Oberseite, Front und Unterseite aus einem gebogenen Blech, Seiten und Rückseite als Deckel. So liegen die großen Buchsenlöcher nicht an einer Biegekante. Gezeichnet ist bisher nur das Testgehäuse.
- **Blanke Stellen innen:** Pulverbeschichtung leitet nicht. Beide Teile brauchen eine unbeschichtete Kontaktstelle, sonst schirmt der Deckel nicht mit ab. Auch die Stelle am Abstandshalter H1 muss blank sein.
- **Farbige Linien:** Dafür ist mehrfarbiger UV-Druck nötig. Ob JLCCNC das bei gebogenem Blech anbietet, ist offen. Alternative ist eine bedruckte Platine als Frontplatte.
- **Platine:** hängt an vier M2,5-Abstandshaltern, 10 mm lang, hinter der Front. Im Metallgehäuse ist nur der an H1 aus Metall, die an H2 bis H4 und ihre Schrauben sind aus Kunststoff. H1 bis H4 sind innen an der Front befestigt, zum Beispiel mit Einpressbolzen, und **keine Löcher von außen**. Die Befestigung mit dem Hersteller klären. So schließt die Hülse der Schalter bündig mit der Front ab und der Hebel steht 6 mm heraus. Das Poti hat innen 2,5 mm Luft zur Front. Schalter und Poti werden nicht mit der Front verschraubt und tragen die Platine nicht.

## Bohrmaße

Lochmitten in mm, von außen gesehen. Vor dem Bohren mit den echten Teilen prüfen. Die [Bohrschablone 1:1](../6_Gehaeuse/bohrschablone_1zu1.pdf) enthält dieselben Maße.

### Front

| Loch | von links | von oben | Durchmesser |
|---|---|---|---|
| INPUT (SW5) | 9,5 | 21 | 5,8 |
| FINE (RV1) | 36 | 21 | 8 |
| COARSE (SW4) | 50,5 | 21 | 5,8 |
| DRY / WET (SW1) | 39 | 49 | 5,8 |
| SEND (SW3) | 12 | 59,5 | 5,8 |
| Abstandshalter innen H1 und H2 | 6,4 und 53,6 | 12,6 | M2,5 |
| Abstandshalter innen H3 | 6,4 | 41 | M2,5 |
| Abstandshalter innen H4 | 53,6 | 39,2 | M2,5 |

### Oben und unten

| Loch | von links | von der Front | Durchmesser | Schraublöcher Ø 3,2 |
|---|---|---|---|---|
| Kombibuchsen INPUT und RETURN, oben | 16 und 44 | 39,1 | 24,5 | Abstand 20 × 23, diagonal |
| XLR SEND und OUTPUT, unten | 16 und 44 | 31,9 | 24,5 | Abstand 19 × 24, diagonal |
| Klinke SEND und OUTPUT, unten | 16 und 44 | 57,5 | 11,5 | – |

Für die Klinkenbuchsen NMJ6HFD2 nennt Neutrik 11,2 mm und höchstens 3 mm Wandstärke. Das Gewinde misst im 3D-Modell 11,1 mm, bei 11,5 mm hat es also etwas Spiel. Scheibe und Mutter verdecken das Loch.

Die großen Löcher haben absichtlich etwas Luft: Neutrik nennt für die Kombibuchse mindestens 23,8 mm und für die XLR-Buchse 24 mm. Die Kombibuchse kommt von innen und muss mit ihrer PUSH-Taste schräg durch das Loch. Die Schalterhebel stehen schräg und brauchen beim Einschieben der Platine etwa 5,2 mm, bei leicht schief sitzenden Schaltern etwas mehr. Deshalb sind ihre Löcher 5,8 mm groß. Den Einbau prüft [`einbau_testen.py`](../5_Tests/einbau_testen.py) am 3D-Modell.

Der Deckel liegt hinten auf dem Rand auf. Zwei Laschen an den Seiten, ein Steg oben und einer unten führen ihn mit 0,4 mm Luft. Gehalten wird er von zwei Schrauben M2,5 von der Seite.

## Poti und Knopf

- Das Poti ragt mit dem Gewinde etwa 0,5 mm und mit der Achse 8 mm aus der Front des Testgehäuses. Bei 1,5 mm Blech ist es 0,5 mm mehr, ebenso bei den Schaltern.
- Drehknopf: [Same Sky SPK-010A](https://www.sameskydevices.com/product/motion-and-control/motion-and-control-accessories/knobs/spk-010a), 11 mm Durchmesser, 13,5 mm hoch, für eine 6-mm-Achse mit flacher Seite (4,5 mm). Sein weißer Strich liegt gegenüber der flachen Seite und passt damit zu den Markierungen auf der Front. Er sitzt etwa 1 mm vor der Front (bei 1,5 mm Blech 1,5 mm), damit er nicht am Gewinde des Potis schleift, und verdeckt das 8-mm-Loch. JLCPCB hat keinen Drehknopf auf Lager und legt lose Teile nicht bei.
- Der Drehweg ist 300°. Die beiden Striche auf der Front markieren die Enden.

## Einkauf

| Quelle | Teile |
|---|---|
| JLC3DP | Testgehäuse und Deckel, [zusammen mit der Platine im selben Warenkorb](https://jlc3dp.com/help/article/How-to-combine-orders-for-JLC3DP-and-JLCPCB-products) |
| JLCPCB | Platine mit allen Widerständen, Kondensatoren und Dioden sowie den vier Goldschaltern und dem Poti |
| Thomann | Neutrik-Buchsen NCJ6FI-S und NC3MD-L-1 |
| Mouser oder ein anderer Elektronikhändler | Drehknopf Same Sky SPK-010A, unter 1 €. Neutrik NMJ6HFD2 für SEND und OUTPUT, etwa 1 € pro Stück. Die NMJ6HFD2-AU mit vergoldeten Kontakten passt auch |

Die vollständige Liste mit Stückzahlen steht in der [README des Projekts](../README.md#2-weitere-teile-pro-box).
