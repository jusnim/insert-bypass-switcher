# Gehäuse

Das Gehäuse ist 96 × 70 × 62 mm groß (Breite × Höhe × Tiefe). INPUT und RETURN sitzen oben, SEND und OUTPUT unten, die Rückseite bleibt frei.

![Alle Seiten mit Beschriftung](../4_Bilder/gehaeuse.png)

Es besteht aus zwei gebogenen Teilen aus Aluminiumblech, 2 mm dick. Metall schirmt schwache Signale ab, vor allem von Mikrofonen. Bestelldateien und Bezugsquellen stehen unter [Bestellung](../1_Bestellung/README.md#gehäuse-bei-jlccnc), die Programme zum Erzeugen in [`2_Quelldateien/Gehaeuse`](../2_Quelldateien/README.md#gehäuse), die Reihenfolge beim Einbau in der [Anleitung zum Nachbauen](7_Nachbauen.md#3-in-das-gehäuse-einbauen).

## Bauweise

- **Gehäuse:** Front, Boden und beide Seiten sind ein Blech, eine Wanne, die oben und hinten offen ist.
- **Deckel:** Oberseite und Rückseite sind das zweite Blech mit nur einer Biegung. Er wird von oben aufgesetzt und mit fünf [Schrauben](../1_Bestellung/README.md#weitere-teile-pro-box) befestigt, zwei oben und drei hinten. Zwischen beiden Teilen sind rundum 0,3 mm Luft, weil gebogenes Blech um bis zu 0,3 mm abweichen kann.
- **Laschen:** An der Wanne sitzen fünf kleine Laschen mit Gewinde für die Deckelschrauben, zwei oben, zwei hinten an den Seiten und eine hinten am Boden.
- **Aussparung für PUSH:** Die Löcher der Kombibuchsen haben nach hinten einen 12 mm breiten Schlitz. So passt der Deckel gerade über Buchse und PUSH-Taste.
- **2 mm Blech:** steif genug für die Stecker, und die Gewinde M2,5 halten direkt im Blech.
- **Schalterplatine:** hängt an vier Abstandshaltern M2,5 aus Metall hinter der Front. Die Abstandshalter sind **10 mm lang**, werden von innen ins Blech gepresst und schließen außen bündig ab, es gibt **keine Schrauben auf der Front**. Unter dem Lack kann man sie schwach sehen. Schalter und Poti werden nicht mit der Front verschraubt und tragen die Platine nicht. Die Hülse der Schalter schließt bündig mit der Front ab, der Hebel steht 6 mm heraus. Das Poti hat innen 2,5 mm Luft zur Front.
- **Buchsenplatine:** steht 6,6 mm hinter der Schalterplatine, damit sich die Lötstellen beider Platinen nicht berühren, und wird nur von ihren Buchsen gehalten: XLR und Klinken am Boden, Kombibuchsen am Deckel. Ziehen und Drücken an den Steckern geht damit ins Blech und nicht in die Platine.
- **Masse:** GND ist an drei Stellen mit dem Gehäuse verbunden: über H1 (Schraubloch oben links, hinten mit CHASSIS beschriftet) und über die Gehäusekontakte G der Buchsen INPUT und OUTPUT. An H2 bis H4 hält das Kupfer 3 mm Abstand zur Lochmitte, deshalb dürfen auch sie aus Metall sein. Auch die Haltelaschen des Potis liegen auf GND. Berührt sein Metall die Front, schadet das nicht. Die Masse von SEND und RETURN bleibt vom Gehäuse getrennt.
- **Blanke Stellen:** Pulverbeschichtung leitet nicht. Innen bleibt alles unbeschichtet, ebenso die Laschen und die Stirnseiten der Abstandshalter, sonst schirmt der Deckel nicht mit ab.
- **Aufdruck:** Gebogene Kanten lassen sich nicht bedrucken. Die farbigen Linien enden deshalb 4 mm vor der Kante und gehen auf der anderen Seite an derselben Stelle weiter.
- **Hinweise auf der Box:** Wer die Doku nicht kennt, soll die wichtigsten Regeln trotzdem einhalten. Deshalb steht jeder Hinweis dort, wo der Fehler passiert: „NO 48V“ auch bei SEND und OUTPUT, weil 48 V von dort kommen, „XLR OR JACK, NOT BOTH“ zwischen den Buchsen und „PEDALS“ bei COARSE −20 dB. Auf der rechten Seite steht eine Kurzanleitung mit Regel und Grund, auf Englisch wie alle Aufschriften.
- **„NO POWER AMP OUTPUTS“ statt „Speaker“:** Auch ein erlaubter Line-Ausgang führt oft zu einem Lautsprecher, nämlich zu einer Aktivbox. „Power amp“ meint nur die Endstufe. Der Hinweis steht auch auf der Rückseite beider Platinen.

## Lochmaße

Lochmitten in mm, von außen gesehen, gemessen ab der Ecke der fertigen Box. Dieselben Maße stehen in den [Zeichnungen](../1_Bestellung/JLCCNC/zeichnung_gehaeuse.pdf).

### Front

| Loch | von links | von oben | Durchmesser |
|---|---|---|---|
| INPUT (SW5) | 27,5 | 21 | 5,8 |
| FINE (RV1) | 54 | 21 | 8 |
| COARSE (SW4) | 68,5 | 21 | 5,8 |
| DRY / WET (SW1) | 57 | 49 | 5,8 |
| SEND (SW3) | 30 | 59,5 | 5,8 |
| Abstandshalter H1 und H2 | 24,4 und 71,6 | 12,6 | 4,22 |
| Abstandshalter H3 | 24,4 | 41 | 4,22 |
| Abstandshalter H4 | 71,6 | 39,2 | 4,22 |

### Oben und unten

| Loch | von links | von der Front | Durchmesser | Schraublöcher Ø 3,2 |
|---|---|---|---|---|
| Kombibuchsen INPUT und RETURN, oben | 32 und 64 | 36,8 | 24,5 | Abstand 20 × 23, diagonal |
| XLR SEND und OUTPUT, unten | 35,1 und 60,9 | 34,3 | 22,5 | Abstand 19,8 × 19,8, diagonal |
| Klinke SEND und OUTPUT, unten | 12,8 und 83,2 | 30,09 | 11,5 | – |
| Deckelschrauben, oben | 7,5 und 88,5 | 10 | 3 | – |

### Rückseite

| Loch | von links | von oben | Durchmesser |
|---|---|---|---|
| Deckelschrauben, seitlich | 7,5 und 88,5 | 34,5 | 3 |
| Deckelschraube, unten | 48 | 62,5 | 3 |

Die Löcher der Abstandshalter richten sich nach dem Einpressteil des Herstellers.

Für die Klinkenbuchsen NMJ6HFD2 nennt Neutrik 11,2 mm und höchstens 3 mm Wandstärke. Das Gewinde misst im 3D-Modell 11,1 mm, bei 11,5 mm hat es also etwas Spiel. Scheibe und Mutter verdecken das Loch.

Die großen Löcher haben absichtlich etwas Luft: Neutrik nennt für die Kombibuchse mindestens 23,8 mm und für die XLR-Buchse mindestens 22 mm. Alle sechs Buchsen sitzen fest auf einer Platine und müssen gleichzeitig in ihre Löcher passen. Die Schalterhebel stehen schräg und brauchen beim Einschieben der Platine etwa 5,2 mm, bei leicht schief sitzenden Schaltern etwas mehr. Deshalb sind ihre Löcher 5,8 mm groß. Den Einbau prüft [`einbau_testen.py`](../5_Tests/Skripte/einbau_testen.py) am 3D-Modell.

## Poti und Knopf

- Das Poti ragt mit dem Gewinde etwa 0,5 mm und mit der Achse 8 mm aus der Front.
- Drehknopf: [SPK-010A](https://www.sameskydevices.com/product/motion-and-control/motion-and-control-accessories/knobs/spk-010a), 11 mm Durchmesser, 13,5 mm hoch, für eine 6-mm-Achse mit flacher Seite (4,5 mm). Sein weißer Strich liegt gegenüber der flachen Seite und passt damit zu den Markierungen auf der Front. Er verdeckt das 8-mm-Loch.
- Der Drehweg ist 300°. Die beiden Striche auf der Front markieren die Enden.
