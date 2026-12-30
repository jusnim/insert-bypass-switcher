# Gehäuse

Das Gehäuse ist 60 × 70 × 68 mm groß (Breite × Höhe × Tiefe). INPUT und RETURN sitzen oben, SEND und OUTPUT unten, die Rückseite bleibt frei.

![Alle Seiten mit Beschriftung](../4_Bilder/gehaeuse.png)

Es besteht aus zwei gebogenen Teilen aus Aluminiumblech, 2 mm dick. Metall schirmt schwache Signale ab, vor allem von Mikrofonen. Bestelldateien und Bezugsquellen stehen unter [Bestellung](../1_Bestellung/README.md#gehäuse-bei-jlccnc), die Programme zum Erzeugen in [`2_Quelldateien/Gehaeuse`](../2_Quelldateien/README.md#gehäuse), die Reihenfolge beim Einbau in der [Anleitung zum Nachbauen](7_Nachbauen.md#3-in-das-gehäuse-einbauen).

## Bauweise

- **Gehäuse:** Front, Ober- und Unterseite sind ein Blech. So liegen die großen Buchsenlöcher nicht an einer Biegekante.
- **Deckel:** Seiten und Rückseite sind das zweite Blech. Es wird von hinten aufgeschoben und mit fünf [Schrauben](../1_Bestellung/README.md#weitere-teile-pro-box) befestigt. Zwischen beiden Teilen sind rundum 0,3 mm Luft, weil gebogenes Blech um bis zu 0,3 mm abweichen kann.
- **Laschen:** Vorn hat das Gehäuse links und rechts je eine Lasche mit Gewinde. Daneben sind auf der Front kurze Schlitze zu sehen, die das Blech beim Biegen braucht. Der Deckel hat oben und unten je eine Lasche.
- **2 mm Blech:** steif genug für die Stecker, und die Gewinde M2,5 halten direkt im Blech.
- **Platine:** hängt an vier Abstandshaltern M2,5 aus Metall hinter der Front. Die Abstandshalter sind **10 mm lang**, werden von innen ins Blech gepresst und schließen außen bündig ab, es gibt **keine Schrauben auf der Front**. Unter dem Lack kann man sie schwach sehen. Schalter und Poti werden nicht mit der Front verschraubt und tragen die Platine nicht. Die Hülse der Schalter schließt bündig mit der Front ab, der Hebel steht 6 mm heraus. Das Poti hat innen 2,5 mm Luft zur Front.
- **Masse:** Nur H1 (Schraubloch oben links, hinten mit CHASSIS beschriftet) verbindet GND mit dem Gehäuse, über einen blanken Ring. An H2 bis H4 hält das Kupfer 3 mm Abstand zur Lochmitte, deshalb dürfen auch sie aus Metall sein. Auch die Haltelaschen des Potis liegen auf GND. Berührt sein Metall die Front, schadet das nicht.
- **Blanke Stellen:** Pulverbeschichtung leitet nicht. Die Laschen und die Stirnseiten der Abstandshalter bleiben unbeschichtet, sonst schirmt der Deckel nicht mit ab.
- **Aufdruck:** Gebogene Kanten lassen sich nicht bedrucken. Die farbigen Linien enden deshalb 4 mm vor der Kante und gehen auf der anderen Seite an derselben Stelle weiter.
- **Hinweise auf der Box:** Wer die Doku nicht kennt, soll die wichtigsten Regeln trotzdem einhalten. Deshalb steht jeder Hinweis dort, wo der Fehler passiert: „NO 48V“ auch bei SEND und OUTPUT, weil 48 V von dort kommen, „XLR OR JACK, NOT BOTH“ zwischen den Buchsen und „PEDALS“ bei COARSE −20 dB. Auf der rechten Seite steht eine Kurzanleitung mit Regel und Grund, auf Englisch wie alle Aufschriften.
- **„NO POWER AMP OUTPUTS“ statt „Speaker“:** Auch ein erlaubter Line-Ausgang führt oft zu einem Lautsprecher, nämlich zu einer Aktivbox. „Power amp“ meint nur die Endstufe. Der Hinweis steht auch auf der Rückseite der Platine.

## Lochmaße

Lochmitten in mm, von außen gesehen, gemessen ab der Ecke der fertigen Box. Dieselben Maße stehen in den [Zeichnungen](../1_Bestellung/JLCCNC/zeichnung_gehaeuse.pdf).

### Front

| Loch | von links | von oben | Durchmesser |
|---|---|---|---|
| INPUT (SW5) | 9,5 | 21 | 5,8 |
| FINE (RV1) | 36 | 21 | 8 |
| COARSE (SW4) | 50,5 | 21 | 5,8 |
| DRY / WET (SW1) | 39 | 49 | 5,8 |
| SEND (SW3) | 12 | 59,5 | 5,8 |
| Abstandshalter H1 und H2 | 6,4 und 53,6 | 12,6 | 4,22 |
| Abstandshalter H3 | 6,4 | 41 | 4,22 |
| Abstandshalter H4 | 53,6 | 39,2 | 4,22 |

### Oben und unten

| Loch | von links | von der Front | Durchmesser | Schraublöcher Ø 3,2 |
|---|---|---|---|---|
| Kombibuchsen INPUT und RETURN, oben | 16 und 44 | 39,1 | 24,5 | Abstand 20 × 23, diagonal |
| XLR SEND und OUTPUT, unten | 16 und 44 | 31,9 | 24,5 | Abstand 19 × 24, diagonal |
| Klinke SEND und OUTPUT, unten | 16 und 44 | 57,5 | 11,5 | – |
| Deckelschrauben, oben | 8 und 52 | 61,5 | 3 | – |
| Deckelschraube, unten | 30 | 61,5 | 3 | – |

Die Löcher der Abstandshalter richten sich nach dem Einpressteil des Herstellers. Die Seiten des Deckels haben je ein Loch Ø 3 für eine Schraube, 6,5 mm hinter der Front und 49,4 mm von oben.

Für die Klinkenbuchsen NMJ6HFD2 nennt Neutrik 11,2 mm und höchstens 3 mm Wandstärke. Das Gewinde misst im 3D-Modell 11,1 mm, bei 11,5 mm hat es also etwas Spiel. Scheibe und Mutter verdecken das Loch.

Die großen Löcher haben absichtlich etwas Luft: Neutrik nennt für die Kombibuchse mindestens 23,8 mm und für die XLR-Buchse 24 mm. Die Kombibuchse kommt von innen und muss mit ihrer PUSH-Taste schräg durch das Loch. Die Schalterhebel stehen schräg und brauchen beim Einschieben der Platine etwa 5,2 mm, bei leicht schief sitzenden Schaltern etwas mehr. Deshalb sind ihre Löcher 5,8 mm groß. Den Einbau prüft [`einbau_testen.py`](../5_Tests/Skripte/einbau_testen.py) am 3D-Modell.

## Poti und Knopf

- Das Poti ragt mit dem Gewinde etwa 0,5 mm und mit der Achse 8 mm aus der Front.
- Drehknopf: [SPK-010A](https://www.sameskydevices.com/product/motion-and-control/motion-and-control-accessories/knobs/spk-010a), 11 mm Durchmesser, 13,5 mm hoch, für eine 6-mm-Achse mit flacher Seite (4,5 mm). Sein weißer Strich liegt gegenüber der flachen Seite und passt damit zu den Markierungen auf der Front. Er verdeckt das 8-mm-Loch.
- Der Drehweg ist 300°. Die beiden Striche auf der Front markieren die Enden.
