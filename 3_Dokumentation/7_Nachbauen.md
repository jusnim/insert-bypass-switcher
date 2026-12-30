# Nachbauen

Alles, was für eine Box nötig ist, also für einen Mono-Kanal. Bilder und Bedienung stehen in der [README des Projekts](../README.md).

## 1. Bestellen

Was wo gekauft wird, steht mit Stückzahlen und Bestellanleitung unter [Bestellung](../1_Bestellung/README.md): Platine bei JLCPCB, Metallgehäuse bei JLCCNC, Buchsen, Knopf und Schrauben einzeln.

## 2. Elkos prüfen

Reihenfolge: erst die Elkos ansehen und messen, dann die Kabel zu den Buchsen anlöten.

**Polung der Elkos ansehen:** Der dunkle Balken auf dem Elko ist Minus. Er muss bei C2 und C3 rechts und bei C4 und C5 oben liegen. Sonst die Platine nicht benutzen und bei JLCPCB reklamieren.

**Elkos messen, wichtig gegen Brummen:** C2 und C3 sollen gleich sein, der genaue Wert ist egal. Das geht mit einem Kapazitätsmessgerät direkt auf der bestückten Platine, solange keine Kabel angeschlossen sind.

1. C2 und C3 jeweils an den beiden Lötstellen des Elkos messen, danach C4 und C5. Ihre Namen sind vom Elko verdeckt: C2 (oben) und C3 (unten) liegen übereinander am rechten Rand, C4 (links) und C5 (rechts) nebeneinander über SEND, siehe [Bild der Platine](../4_Bilder/platine.png).
2. Höchstens 4 % Unterschied (bei 22 µF etwa 0,9 µF): nichts tun.
3. Mehr Unterschied: Die Box funktioniert, kann aber etwas mehr brummen, in WET und bei SEND ON auch in DRY. Eine andere Platine nehmen oder einen der beiden Elkos tauschen.

## 3. In das Gehäuse einbauen

**Welches Kabel an welchen Kontakt?** Die Zahlen 1, 2 und 3 stehen auf der Platine und an den XLR-Kontakten.

| Platine | Bedeutung | XLR NC3MD-L-1 | Klinke NMJ6HFD2 | Kombi NCJ6FI-S |
|---|---|---|---|---|
| 1 | Masse | 1 | S | 1 und S |
| 2 | Ton + | 2 | T | 2 und T |
| 3 | Ton − | 3 | R | 3 und R |

- INPUT und RETURN: je eine Kombibuchse. SEND und OUTPUT: von der Platine zur XLR-Buchse und von dort weiter zur Klinke.
- **TN, RN und SN an der Klinke bleiben frei.** Das sind Schaltkontakte, die sich beim Einstecken öffnen. Dort angelötet bleibt die Buchse stumm, obwohl sie ohne Stecker Durchgang hat.
- **So liegen die Kontakte der Klinke**, wenn sie eingebaut ist (Stifte zur Front) und du von hinten hineinschaust: **rechts** von unten nach oben S, R, T. Links liegen SN, RN, TN. Vor dem Löten nachmessen: Stereostecker einstecken, dann hat T Durchgang zur Spitze, R zum Ring und S zum Schaft.
- **G (Gehäuse) an SEND und RETURN bleibt frei.**

1. **Kabel an die Platine löten**, etwa 12 cm lang, Litze 0,25 bis 0,5 mm². Von hinten durchstecken, vorne verlöten. Sind Löcher beim Bestücken mit Zinn zugelaufen, vorher absaugen.
2. **Platine** von hinten einsetzen, alle vier Schrauben erst ansetzen, dann festziehen. Jetzt den Knopf aufstecken und die Platine dabei von hinten abstützen. Sind die Kombibuchsen drin, passt sie nicht mehr hindurch.
3. **Vor dem Kleben prüfen:** Bewegen sich alle vier Schalter und der Knopf frei? Danach kommt die Platine nur noch schwer heraus. Dann die **Muttern für die XLR-Buchsen innen festkleben**, solange noch Platz ist: Schraube von außen durchstecken, Mutter innen aufdrehen, mit einem Tropfen Kleber am Rand sichern, Schraube wieder heraus. Später kommt man an die beiden vorderen Muttern nicht mehr heran.
4. **XLR-Buchsen:** Kabel durch das große Loch nach außen ziehen, anlöten. Gleich drei weitere Kabel, etwa 10 cm lang, für die Klinke mit anlöten und nach innen führen. **Jetzt, vor dem Einsetzen,** Pin 1, 2 und 3 gegen die Lötpunkte der Platine messen (Abschnitt 4, erste Zeile), danach verdeckt die Buchse sie. Dann die Buchse von außen einsetzen und anschrauben, der Riegel zeigt zur Front. Löst sich eine Mutter vom Kleber, mit einer Spitzzange halten.
5. **Klinkenbuchsen** verdrahten und von innen einsetzen, die Stifte zeigen zur Front. Ihre Mitte liegt 57,5 mm hinter der Front. Die Kunststoffmuttern haben Schlüsselweite 15 mm und werden handfest angezogen. Zwischen Stiften und hinterer XLR-Schraube sind nur etwa 0,5 mm Platz: Stifte mit Schrumpfschlauch isolieren, **auch den freien Stift SN**, der liegt am nächsten. Keine längeren Schrauben nehmen.
6. **Kombibuchsen** verdrahten. **Jetzt, vor dem Einsetzen,** beide genauso gegen die Lötpunkte der Platine messen, danach kommt man kaum noch heran. Dann von innen einsetzen, die PUSH-Taste zeigt nach hinten: etwa 30° neigen, zuerst die PUSH-Taste durch das Loch schieben, dann gerade stellen und von oben anschrauben.
7. **Restliche Messungen** aus Abschnitt 4, danach den Deckel gerade von hinten aufschieben und mit fünf Schrauben M2,5 × 5 mm befestigen: links, rechts, zwei oben, eine unten. Die breite Lasche gehört nach oben.

- **Masse am Gehäuse:** Die vier Abstandshalter sind **10 mm lang**, aus Metall und schon eingepresst. Nur der am Schraubloch oben links (H1, blanker Ring, hinten mit CHASSIS beschriftet) verbindet GND mit dem Gehäuse. An den drei anderen Löchern liegt kein Kupfer. Die Stirnseite bei H1 muss blank sein, sonst den Lack dort abkratzen.
- Das Poti wird nicht mit der Front verschraubt. Das Gewinde steckt nur im 8-mm-Loch.
- Knopf FINE: die flache Seite der Bohrung auf die flache Seite der Achse stecken und aufdrücken. Er passt nur in einer Stellung und soll **etwa 1 mm Abstand zur Front** behalten. Das Gewinde des Potis steht etwas vor der Front, der Knopf darf es nicht berühren. Schleift er, etwas weiter herausziehen. Am linken Anschlag zeigt der Strich auf „−37 dB“, am rechten auf „−3 dB“.
- Kabel an der Platine gegen Zug sichern.
- **Aufstellen:** SEND und OUTPUT gehen nach unten heraus. Mit eingesteckten Kabeln die Box auf die Rückseite legen, Front nach oben, und die Kabel gegen Zug sichern. Winkelstecker an den Klinken zur Seite drehen, nicht nach hinten.
- **Reparatur:** Zum Ausbauen der Platine den Knopf abziehen, dann Kombi-, Klinken- und XLR-Buchsen herausnehmen (Kabel ablöten) und die beiden vorderen geklebten XLR-Muttern lösen, die hinteren können bleiben. Vorher lässt sich die Platine nur wenige Millimeter bewegen. Nicht mit Gewalt ziehen, sonst reißen Lötstellen.

## 4. Vor dem ersten Anschließen messen

Mit dem Multimeter, ohne angeschlossene Geräte.

| Messung | Stellung | Soll |
|---|---|---|
| Jede Buchse, Pin 1, 2 und 3 gegen Lötpunkt 1, 2 und 3 auf der Platine, **jeweils vor dem Einsetzen** (Abschnitt 3, Schritt 4 und 6) | beliebig | 0 Ω, richtig zugeordnet |
| INPUT und RETURN: Klinkenkontakte S, T und R gegen Pin 1, 2 und 3 derselben Buchse, **vor dem Einsetzen** (Abschnitt 3, Schritt 6) | beliebig | 0 Ω: S an 1, T an 2, R an 3 |
| Pin 1 RETURN gegen Pin 1 INPUT | beliebig | 100 Ω |
| Pin 1 SEND gegen Gehäuse | beliebig | 100 Ω, nicht 0 Ω |
| Pin 1 INPUT gegen Gehäuse und gegen Deckel, an einer blanken Stelle | beliebig | 0 Ω. Sonst Lack an H1 oder unter einer Deckelschraube abkratzen, der Deckel schirmt sonst nicht |
| Klinke SEND und OUTPUT **mit eingestecktem Stereokabel**: Spitze, Ring, Schaft am freien Kabelende gegen XLR Pin 2, 3, 1 derselben Buchse | beliebig | 0 Ω. Sonst sind TN, RN, SN statt T, R, S angelötet |
| SEND und OUTPUT, Pin 1, 2 und 3 untereinander | beliebig | kein dauerhafter Durchgang |
| Alle vier Buchsen, Pin 1, 2 und 3, jede Buchse gegen jede andere, außer Pin 1 gegen Pin 1 | DRY, SEND ON | überall über 1 kΩ. Weniger bedeutet eine Lötbrücke |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, DRY | 7,2 kΩ |
| INPUT Pin 2 gegen Pin 1 | INPUT 0 dB, WET | 13,0 kΩ |
| INPUT Pin 2 gegen Pin 3 | INPUT −34 dB | 9,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE rechts | 28,7 kΩ (±2 kΩ) |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE links | 20,6 kΩ |
| RETURN Pin 2 gegen Pin 3 | COARSE −20 dB, WET, FINE Mitte | etwa 22 kΩ. Bei etwa 25 kΩ ist es ein lineares Poti (B103), also das falsche |
