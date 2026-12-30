# Konzept V23: Box ohne Löten

> **Stand 30.12.2026: Entwurf.** Geprüft ist nur, ob alles in die Box passt. Platinen, Gehäuse und Bestelldateien gibt es noch nicht. Bestellbar ist nur V22.

**Ziel:** JLCPCB lötet auch alle Buchsen. Von Hand wird nur noch gesteckt und geschraubt. Die Schaltung bleibt gleich.

![Seitenansicht mit vier Platinen](../4_Bilder/v23_konzept.png)

## Aufbau

| Platine | Darauf | Buchsen |
|---|---|---|
| Hauptplatine | Schalter, Poti und Schaltung wie bei V22, statt der Lötstellen für Kabel zwei Steckverbinder | – |
| Kombi-Platine | INPUT und RETURN | 2 × Neutrik NCJ6FI-H |
| XLR-Platine | SEND und OUTPUT | 2 × Neutrik NC3MAH |
| Klinken-Platine | SEND und OUTPUT | 2 × Neutrik NMJ6HFD2-AU |

Lagerbestand und Preise stehen unter [Alternativen](6_Alternativen.md#buchsen-die-jlcpcb-bestückt).

**Warum nicht alles auf eine Platine?** Oben und unten stecken die Buchsen im Blech, vorne die Schalterhebel. Als ein starres Teil lässt sich das nicht einsetzen.

## Was sich am Gehäuse ändert

- **Tiefe:** 72 statt 68 mm.
- **Oben:** Die Löcher bleiben gleich.
- **Unten:** Die XLR-Buchse braucht mindestens 22 mm Durchmesser (gerechnet mit 22,5) und Schraublöcher im Abstand 19,8 × 19,8 mm. Sie sitzt innen, 33 mm hinter der Front. Die Klinken sitzen 55 mm hinter der Front.

## Geprüft mit den 3D-Modellen von Neutrik

| Frage | Ergebnis |
|---|---|
| Stoßen Teile aneinander? | Nein. Am engsten ist es zwischen Kombibuchse und Deckel: 0,5 mm |
| Lässt sich die Kombi-Platine einsetzen? | Ja, sie muss dabei bis etwa 40° gekippt werden |
| Lassen sich XLR- und Klinken-Platine einsetzen? | Ja, fast gerade. Reihenfolge: Hauptplatine, Kombi, XLR, Klinke |

Noch nicht dabei sind Steckverbinder und Kabel.

## Noch offen

- [ ] Steckkabel aussuchen: fertig zu kaufen, nicht verpolbar, und flach genug für die 10 mm zwischen Hauptplatine und Front
- [ ] Bei JLCPCB klären, ob Buchsen über den Rand der Platine stehen dürfen. Eine veröffentlichte Regel wurde nicht gefunden
- [ ] Platinen zeichnen und Leiterbahnen legen
- [ ] Gehäuse, Aufdruck und Zeichnungen anpassen
- [ ] Brummen, Übersprechen in den Kabeln und Einbau neu prüfen
- [ ] Kosten: Für mehrere verschiedene Platinen in einer Bestellung nennt JLCPCB bei „Economic“ [8,18 $ je weitere Platine](https://jlcpcb.com/help/article/pcb-assembly-price), bei vier Platinen also rund 25 $ pro Bestellung
