# Brummen

Die Schaltung ist auf möglichst wenig Brummen ausgelegt. Zwei Dinge sorgen dafür: gleiche Leitungen und getrennte Massen. Alle Werte sind gerechnet.

## FINE und Brummen

Das Gerät an OUTPUT bildet die Differenz aus Pin 2 und Pin 3. Brummen, das beide Leitungen gleich trifft, hebt sich dabei auf. Dafür müssen beide Leitungen gleich behandelt werden. FINE liegt deshalb quer zwischen den Leitungen und wirkt auf beide immer gleich.

Rest am OUTPUT bei WET für 1 mV Störung zwischen den Massen, in 95 % der Fälle weniger, ungünstigste Stellung von FINE:

| | COARSE 0 dB | COARSE −20 dB |
|---|---|---|
| **Box wie gebaut, C2 und C3 nachgemessen** | **ca. 3 µV** | **ca. 0,4 µV** |
| Elkos ungeprüft (±20 %) | ca. 23 µV | ca. 4 µV |
| Pedal mit 1 kΩ und Mono-Klinke | ca. 280 µV | ca. 8 µV |
| *Zum Vergleich:* Doppelpoti, wie geliefert | ca. 70 µV | ca. 30 µV |
| *Zum Vergleich:* Doppelpoti, Hälften und Elkos auf 2 % ausgesucht | ca. 7 µV | ca. 3 µV |

Der Rest kommt fast nur von C2 und C3: Bei 50 Hz wirkt jeder wie etwa 145 Ω, bei ±20 % Toleranz aber zwischen 121 und 181 Ω. Deshalb werden sie auf der fertigen Platine [nachgemessen](7_Nachbauen.md#2-elkos-prüfen). Bei einem Gerät ohne Schutzleiter ist die Störung etwa 16-mal so groß. Kabel, Abschirmung und die Eingänge der anderen Geräte sind nicht mitgerechnet und können überwiegen.

## Masse: Ground Loop Breaker

**Das Problem:** Zwei Geräte mit Netzstecker sind schon über den Schutzleiter miteinander verbunden. Verbindet man zusätzlich ihre Audiokabel, entsteht ein geschlossener Kreis, die Masseschleife. Darin fließt ein kleiner 50-Hz-Strom über die Kabelschirme, und der ist als Brummen zu hören.

**Die Lösung:** Die Box hat zwei getrennte Massen. INPUT, OUTPUT und das Gehäuse liegen auf GND, SEND und RETURN auf LOOP_GND. Verbunden sind sie nur über drei Wege, die parallel liegen:

- **R4 (100 Ω)** bremst den Brummstrom, hält beide Seiten aber auf fast gleichem Potenzial.
- **C1 (10 nF)** verbindet die Schirme für Funkfrequenzen, bei 50 Hz wirkt er praktisch nicht.
- **D1 bis D4** leiten erst ab etwa 1,2 V und begrenzen die Spannung bei einem Fehler.

**Geht dabei Bass verloren?** Nein. Der Ton läuft über Pin 2 und 3, R4 liegt nur in der Masse (Pin 1). Gebremst wird also nur der Störstrom in den Kabelschirmen, nicht der Ton.

Einen Schalter (Ground Lift) braucht es dafür nicht.

> [!WARNING]
> **Pin 1 von SEND und RETURN darf das Metallgehäuse nicht berühren.** Sonst ist der Ground Loop Breaker überbrückt und wirkungslos, und es kann brummen. Beim Einbau bleibt deshalb der [Kontakt G](7_Nachbauen.md#3-in-das-gehäuse-einbauen) frei.

| Fall | Wirksames Bauteil | Ergebnis |
|---|---|---|
| Masseschleife, ca. 1 mV | R4 | Strom sinkt von 10 mA auf ca. 0,01 mA |
| Bearbeitungsgerät ohne Schutzleiter, ca. 0,16 mA | R4 | ca. 16 mV zwischen den Massen |
| Funk ab etwa 1 MHz | C1 | nur noch ca. 16 Ω zwischen den Massen |
| Spannung über etwa 1,2 V | D1 bis D4 | Dioden leiten und schützen R4 |

Bei vier Boxen liegen die Verbindungen parallel, aus 100 Ω werden zusammen 25 Ω. Das bremst die Masseschleife weiterhin auf etwa ein 250stel.

## Was trotzdem brummen kann

- Der Ground Loop Breaker trennt SEND/RETURN von INPUT/OUTPUT. Hängen an INPUT ein geerdetes Gerät mit unsymmetrischem Ausgang (PC, Keyboard) und an OUTPUT ein geerdetes Mischpult, kann es zwischen diesen beiden brummen. Auch Cinch-Geräte an RETURN brummen bei COARSE 0 dB stärker (am Line-Eingang gerechnet etwa 100 bis 160 µV je 1 mV Störung). Abhilfe: Line-Übertrager am unsymmetrischen Gerät.
- Ein Gerät mit Netzteil ohne Schutzleiter, zum Beispiel ein Laptop, kann trotz Ground Loop Breaker brummen. Nur Übertrager trennen vollständig.
