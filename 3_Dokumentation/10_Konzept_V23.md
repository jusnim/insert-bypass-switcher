# Warum V23 zwei Platinen hat

**Ziel:** Gelötet wird bei JLCPCB, auch die Buchsen. Von Hand wird nur noch gesteckt und geschraubt ([Anforderung R12](1_Anforderungen.md#anforderungen)). Die Schaltung ist dieselbe wie bei V22.

## Welche Aufteilung?

Gebühren laut [Preisliste von JLCPCB](https://jlcpcb.com/help/article/pcb-assembly-price) (Einrichtung, Schablone, weitere Platinen, Halterungen), **umgelegt auf 1 Gerät** bei der Mindestmenge von 2 Stück. Buchsen und Kabel kommen dazu.

| Aufteilung | Box (B × H × T) | Gebühren pro Gerät | Ergebnis |
|---|---|---|---|
| V22: 1 Platine, Buchsen selbst löten | 60 × 70 × 68 mm | ca. 5 $ | 36 Lötstellen von Hand |
| 1 Platine, Schalter vorne und Buchsen hinten | etwa 94 × 70 × 50 mm | ca. 42 $ | teuer, weil beide Seiten bestückt werden. Lässt sich nicht einsetzen, weil Hebel und Buchsen in verschiedene Richtungen zeigen |
| **2 Platinen: vorne Schalter, dahinter alle Buchsen** | 96 × 70 × 62 mm | **ca. 9 $** | **gewählt** |
| 4 Platinen: Schalter, Kombi, XLR, Klinken | 60 × 70 × 72 mm | ca. 17 $ | kleiner, aber mehr Kabel und umständlicher Einbau |

## Verbindung der Platinen

Zwei flache Folienkabel mit je 16 Adern. Sie werden gesteckt, nicht gelötet ([Einbau](7_Nachbauen.md#3-in-das-gehäuse-einbauen)).

| Kabel | Leitungen, von vorn gesehen von links |
|---|---|
| J1, LEFT | GND, INPUT +, INPUT −, GND, LOOP_GND, SEND +, SEND −, LOOP_GND |
| J2, RIGHT | LOOP_GND, RETURN +, RETURN −, LOOP_GND, GND, OUTPUT +, OUTPUT −, GND |

**Weg der Kabel:** Links und rechts neben den Buchsen ist Platz, dazwischen nicht. Deshalb liegen die Stecker beider Platinen außen, genau hintereinander. Jedes Kabel geht vom vorderen Stecker nach oben, durch je einen Schlitz in beiden Platinen und von oben in den hinteren Stecker. Die übrige Länge liegt als Schlaufe hinter der Buchsenplatine.

**Steifes Kabelende:** Die Enden sind laut [Datenblatt](https://www.we-online.com/components/products/datasheet/687616100002.pdf) auf 8 ± 2 mm verstärkt und lassen sich dort nicht biegen. Zwischen Stecker und Schlitz sind deshalb gut 10 mm frei. Das prüfen [`passung_testen.py` und `einbau_testen.py`](../5_Tests/README.md).

- **Jede Leitung benutzt zwei Adern.** Hat eine keinen Kontakt, läuft der Ton trotzdem.
- **Masse links und rechts neben jedem Tonpaar** schirmt die beiden Signale im selben Kabel voneinander ab. INPUT und RETURN laufen in verschiedenen Kabeln. Die Masse neben RETURN ist nur auf der Buchsenplatine angeschlossen, damit über sie kein Strom fließt.
- **Der [Ground Loop Breaker](9_Brummen.md#masse-ground-loop-breaker) sitzt auf der Buchsenplatine.** So läuft ein Fehlerstrom zwischen den Geräten über breites Kupfer direkt von Buchse zu Buchse und nicht durch die dünnen Folienkabel.
- **Übersprechen:** überschlagen höchstens 1 pF zwischen RETURN und OUTPUT. Der [Szenarientest](../5_Tests/Ergebnisse/ergebnis_szenarien.md) rechnet mit 2 pF, also ungünstiger.

## Was noch unsicher ist

- **Buchsen über dem Platinenrand:** Dazu nennt JLCPCB keine Regel, deshalb vor dem Bestellen [nachfragen](../1_Bestellung/README.md#platinen-bei-jlcpcb).
- **Genauigkeit:** Alle sechs Buchsen sitzen fest auf einer Platine und müssen zusammen in die Löcher passen. Am 3D-Modell ist Luft dafür eingeplant, gebaut ist noch nichts.
- **Folienkabel:** Sie sind nicht geschirmt. Das Metallgehäuse und die Masseadern übernehmen das, gemessen ist es nicht.
