# Nachbauen

Alles, was für eine Box nötig ist, also für einen Mono-Kanal. Bilder und Bedienung stehen in der [README des Projekts](../README.md).

## 1. Bestellen

Alles nach der [Bestellanleitung](../1_Bestellung/README.md) kaufen.

## 2. Elkos prüfen

Beides an der Schalterplatine, bevor die Folienkabel eingesteckt sind.

**Polung der Elkos ansehen:** Der dunkle Balken auf dem Elko ist Minus. Er muss bei C2 und C3 rechts und bei C4 und C5 oben liegen. Sonst die Platine nicht benutzen und bei JLCPCB reklamieren.

**Elkos messen, wichtig gegen Brummen:** C2 und C3 sollen gleich sein, der genaue Wert ist egal. Das geht mit einem Kapazitätsmessgerät direkt auf der bestückten Platine, solange keine Kabel angeschlossen sind.

1. C2 und C3 jeweils an den beiden Lötstellen des Elkos messen, danach C4 und C5. Ihre Namen sind vom Elko verdeckt: C2 (oben) und C3 (unten) liegen übereinander am rechten Rand, C4 (links) und C5 (rechts) nebeneinander über SEND, siehe [Bild der Schalterplatine](../4_Bilder/schalterplatine.png).
2. Höchstens 4 % Unterschied (bei 22 µF etwa 0,9 µF): nichts tun.
3. Mehr Unterschied: Die Box funktioniert, kann aber etwas mehr brummen, in WET und bei SEND ON auch in DRY. Eine andere Platine nehmen oder einen der beiden Elkos tauschen.

## 3. In das Gehäuse einbauen

Gelötet wird nichts. Nötig sind ein Schraubendreher, ein Schlüssel mit 15 mm und etwas Ruhe bei den Folienkabeln.

**So funktionieren die Kabelstecker:** Riegel mit dem Fingernagel hochklappen, Kabel gerade bis zum Anschlag einschieben, Riegel zuklappen. **Die blanken Kontakte am Kabelende zeigen zur Platine**, die blaue Seite zeigt zu dir. Das gilt an allen vier Steckern. Das Kabel nicht scharf knicken, nur biegen.

1. **Kabel an die Schalterplatine stecken:** je eins von oben an J1 (LEFT) und J2 (RIGHT). Dann das freie Ende durch den Schlitz darüber nach hinten führen. Die ersten 10 mm am Stecker sind steif, erst danach biegen.
2. **Schalterplatine einsetzen:** etwa 2 cm hinter der Front von oben in die Wanne senken, dann nach vorn schieben, bis die Hebel durch die Löcher schauen. Alle vier Schrauben erst ansetzen, dann festziehen. Jetzt den Knopf aufstecken und die Platine dabei von hinten abstützen.
3. **Prüfen:** Bewegen sich alle vier Schalter und der Knopf frei?
4. **Kabel an die Buchsenplatine stecken:** Die Buchsenplatine hinter die Wanne halten, Buchsen nach hinten. Jedes Kabel von vorn durch den Schlitz direkt gegenüber führen und dahinter von oben einstecken: an J1 (LEFT) und J2 (RIGHT). „LEFT“ und „RIGHT“ gelten von vorn gesehen, von hinten ist es umgekehrt. Nicht überkreuzen.
5. **Buchsenplatine einsetzen:** etwa 5 cm höher als ihre Endlage von hinten über die Wanne schieben, dann gerade nach unten senken, bis XLR und Klinken durch ihre Löcher im Boden schauen. Die Kabel sind dabei fast gestreckt, nicht daran ziehen. Danach liegt der Rest als Schlaufe hinter der Platine über den Klinkenbuchsen.
6. **Unten befestigen:** Scheiben und Muttern der Klinkenbuchsen handfest anziehen, dann die XLR-Buchsen mit vier Blechschrauben anschrauben.
7. **Messen** nach Abschnitt 4.
8. **Deckel** gerade von oben aufsetzen, die PUSH-Tasten passen durch die Schlitze. Zuerst die Kombibuchsen mit vier Blechschrauben anschrauben, dann die fünf Deckelschrauben: zwei oben, drei hinten.

- **Masse am Gehäuse:** Die Stirnseite des Abstandshalters bei [H1](4_Gehaeuse.md#bauweise) muss blank sein, sonst den Lack dort abkratzen.
- Das Poti wird nicht mit der Front verschraubt.
- Knopf FINE: die flache Seite der Bohrung auf die flache Seite der Achse stecken und aufdrücken. Er passt nur in einer Stellung und soll **etwa 1 mm Abstand zur Front** behalten. Das Gewinde des Potis steht etwas vor der Front, der Knopf darf es nicht berühren. Schleift er, etwas weiter herausziehen. Am linken Anschlag zeigt der Strich auf „−37 dB“, am rechten auf „−3 dB“.
- **Aufstellen:** SEND und OUTPUT gehen nach unten heraus. Mit eingesteckten Kabeln die Box auf die Rückseite legen, Front nach oben. Winkelstecker an den Klinken zur Seite drehen, nicht nach hinten.
- **Reparatur:** in umgekehrter Reihenfolge. Vor dem Herausziehen eines Folienkabels immer den Riegel hochklappen.

## 4. Vor dem ersten Anschließen messen

Mit dem Multimeter, ohne angeschlossene Geräte.

| Messung | Stellung | Soll |
|---|---|---|
| Pin 1 RETURN gegen Pin 1 INPUT | beliebig | 100 Ω |
| Pin 1 SEND gegen Gehäuse | beliebig | 100 Ω, nicht 0 Ω |
| Pin 1 INPUT gegen Gehäuse und gegen Deckel, an einer blanken Stelle | beliebig | 0 Ω. Sonst Lack an H1 oder unter einer Deckelschraube abkratzen, der Deckel schirmt sonst nicht |
| Klinke SEND und OUTPUT **mit eingestecktem Stereokabel**: Spitze, Ring, Schaft am freien Kabelende gegen XLR Pin 2, 3, 1 derselben Buchse | beliebig | 0 Ω |
| SEND und OUTPUT, Pin 1, 2 und 3 untereinander | beliebig | kein dauerhafter Durchgang |
| Alle vier Buchsen, Pin 1, 2 und 3, jede Buchse gegen jede andere, außer Pin 1 gegen Pin 1 | DRY, SEND ON | überall über 1 kΩ. Weniger bedeutet einen Kurzschluss |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, DRY | 7,2 kΩ |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, WET | 13,0 kΩ |
| INPUT Pin 2 gegen Pin 3 | INPUT −34 dB | 9,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE rechts | 28,7 kΩ (±2 kΩ) |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE links | 20,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE Mitte | etwa 22 kΩ. Bei etwa 25 kΩ ist es ein lineares Poti (B103), also das falsche |
| Kapazität SEND Pin 2 gegen Pin 3, dabei an INPUT Pin 2 mit Pin 3 verbunden | INPUT 0 dB, SEND ON | etwa 11 µF. Sonst sitzt das linke Folienkabel (J1) nicht richtig |
| Kapazität OUTPUT Pin 2 gegen Pin 3, dabei an INPUT Pin 2 mit Pin 3 verbunden | INPUT 0 dB, DRY, SEND OFF | etwa 11 µF. Sonst sitzt das rechte Folienkabel (J2) nicht richtig |
