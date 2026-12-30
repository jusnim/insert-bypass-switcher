# Alternativen und Ideen

## Verworfene Lösungen

### Pegel

| Alternative | Warum nicht gewählt |
|---|---|
| Lautstärke nur am Bearbeitungsgerät einstellen | hängt vom Gerät ab, bei Software mehr Rauschen |
| Einfaches Poti nur hinter COARSE −20 dB | FINE hätte bei COARSE 0 dB keine Wirkung, zwischen 0 und −20 dB gäbe es keine Zwischenwerte |
| Doppelpoti 2 × 10 kΩ, je ein Regler pro Leitung | echte 0 dB und gleichmäßiger Regelweg, aber die Hälften sind nie gleich und es [brummt mehr](9_Brummen.md#fine-und-brummen) |
| Doppelpoti mit 2 × 5 kΩ | etwas feiner einstellbar, in dieser Bauform aber nicht im Handel gefunden |
| Aktiver Verstärker | braucht Strom, DRY bei Stromausfall wäre aufwendiger |
| PAD-Schalter an den angeschlossenen Geräten statt SW5 | zwei Schalter pro Gerätewechsel, danach RETURN LEVEL neu einstellen |
| Dritte Stufe MID | unnötig, brauchte einen schwer erhältlichen Schalter |
| COARSE mit 0 / −10 / −20 dB | feiner zwischen −10 und −20 dB. R1 und R2 müssten aber auf etwa 3 kΩ sinken: Bei −20 dB steigt das Brummen mit Pedal von etwa 8 auf 13 µV, ohne Pedal von 0,35 auf 0,9 µV. Der passende Schalter mit Goldkontakten (Nidec ATE2E-2M3-10-Z, C2921533) war am 30.12.2026 nicht auf Lager |
| COARSE oben mit −4 dB | ein Gerät ohne Verstärkung wäre immer zu leise |

### FINE: wie der Pegel eingestellt wird

Gewählt ist ein einfaches Poti quer zwischen Pin 2 und 3, weil möglichst wenig Brummen wichtiger ist als exakt 0 dB. Den Vergleich in Zahlen zeigt [Brummen](9_Brummen.md#fine-und-brummen). Fest vorgegeben waren: passiv, FINE stufenlos, kein zusätzlicher Schalter, Pedale müssen gehen.

| Lösung | Brummen | Stufenlos | Echte 0 dB | Nachteile |
|---|---|---|---|---|
| **Einfaches Poti quer (gewählt)** | sehr gering | ja | nein, −3 dB | bei COARSE 0 dB unter etwa −20 dB nur grob einstellbar |
| Querpoti mit Schalter FINE ON / OFF | sehr gering | ja | ja, bei OFF | dreipoliger Schalter, mehr Platz, nur etwa 1,5 dB Gewinn |
| Doppelpoti, Hälften ausgesucht | gering | ja | ja | jedes Poti ausmessen, etwa das Zwei- bis Achtfache an Brummrest |
| Einfaches Poti in nur einer Leitung | stark | ja | fast | macht die Leitungen ungleich |
| Stufenschalter mit festen Widerständen | sehr gering | nein | ja | groß, viele Widerstände |
| Aktive Schaltung | sehr gering | ja | ja | braucht Strom |
| Übertrager an SEND und RETURN | am geringsten, trennt die Masse | ja | fast | teuer und groß, lässt sich aber extern dazustecken |

R18 und R19 bestimmen, wie laut FINE ganz rechts ist und wie viel Last das Gerät an RETURN ganz links sieht. Das Brummen ändert sich kaum. Gerechnet bei COARSE 0 dB:

| R18, R19 | FINE rechts | Kleinste Last | Unter 600 Ω | Brummen |
|---|---|---|---|---|
| **300 Ω (gewählt)** | −2,6 dB | 600 Ω | nie | 2,3 µV |
| 220 Ω | −2,1 dB | 440 Ω | leiser als etwa −13 dB | 2,4 µV |
| 68 Ω | −1,1 dB | 136 Ω | leiser als etwa −4 dB | 2,6 µV |

300 Ω, weil FINE dann ohne Einschränkung von rechts bis −20 dB und weiter benutzt werden kann.

### Masse

| Alternative | Warum nicht gewählt |
|---|---|
| Direkt verbunden | eine Masseschleife kann brummen |
| Ganz offen | kein gemeinsamer Bezug bei Geräten ohne Schutzleiter, Schirm gegen Funk schlechter |
| Nur Kondensator | bei 50 Hz kein gemeinsamer Bezug |
| Nur Widerstand | Schirm gegen Funk nur teilweise wirksam |
| Schalter GND/LIFT | muss von Hand gestellt werden, bei mehreren Boxen überall gleich |
| Übertrager | trennt am besten, kostet für acht Stück aber ca. 83 € (NTE1) bis 495 € (NTL1) |

### Schalter und Schutz

| Alternative | Warum nicht gewählt |
|---|---|
| Große Kippschalter mit Silberkontakten | Silber kann bei Mikrofonpegel mit der Zeit knacken, größer und höher |
| Goldschalter Multicomp Pro 2MD1T2B2M2RE | gut, bei JLCPCB am 30.12.2026 aber mit Bestand 0, müsste man selbst einlöten |
| Ultraminiatur Dailywell 2UD1T1A1M2RES | auf Lager, aber nur 10,8 mm hoch: Der Hebel reicht nicht durch die Front |
| Poti Bourns PTV09A-4020F-A502 (C5848780), von JLCPCB bestückt | 5 kΩ logarithmisch, am 30.12.2026 aber Bestand 0, nur per Vorbestellung ab 10 Stück |
| Poti Alpha RD901F-40-15R1-A5K mit R18 und R19 150 Ω | regelt bei COARSE −20 dB etwas feiner und endet rechts bei −2 dB, müsste man aber selbst kaufen und einlöten. Passt weiterhin auf die Platine |
| Doppelpoti ALPS RK09L12D0A1T (C470488), beide Hälften parallel | elektrisch wie 5 kΩ logarithmisch, 1.116 auf Lager. Braucht aber ein 9,5-mm-Loch und einen Schlitz in der Front, die Achse steht 18 mm heraus |
| Lineare 5-kΩ-Potis (ALPS RK09K, auf Lager) | fast der ganze Regelbereich liegt auf dem ersten Zehntel des Drehwegs |
| Kein Schutz gegen 48 V | ein Kondensatormikrofon auf einem anderen Kanal setzt alle vier Kanäle unter Spannung |
| Kondensatoren nur an RETURN | schützen nur dieses Gerät, das Umschalten knallt weiter |
| Schalter vertieft einbauen | mit dem Finger schwer zu bedienen, aus Blech aufwendig |
| Schiebeschalter | Stellung schlechter zu sehen |

## Weniger löten

Noch nicht entschieden. Stand der Suche: 30.12.2026.

| Lösung | Lötstellen von Hand | Haken |
|---|---|---|
| **Jetzt:** Kabel an Platine und Buchsen | 36 | – |
| XLR-Buchsen mit Schraubklemmen ([NC3MD-S-1-B](https://www.neutrik.com/en/product/nc3md-s-1-b)) | 30 | Platz im Gehäuse noch nicht geprüft |
| Steckverbinder auf der Platine, Kabel mit fertigem Stecker | 24 | an den Buchsen wird weiter gelötet. Zwischen Platine und Front sind nur 10 mm Platz |
| Beides zusammen | 18 | Kombi- und Klinkenbuchsen mit Klemmen wurden nicht gefunden |
| Buchsen direkt auf Platinen, von JLCPCB bestückt | 0 | größerer Umbau: neue Platine, neue Löcher im Gehäuse, alles neu prüfen |

### Buchsen, die JLCPCB bestückt

JLCPCB führt passende Buchsen als bestückbar („Wave Soldering“, Bestückung „Economic“ und „Standard“). Stand 30.12.2026, Preis pro Stück:

| Anschluss | Typ | Lager | Preis |
|---|---|---|---|
| INPUT, RETURN | Neutrik NCJ6FI-H ([C368484](https://jlcpcb.com/partdetail/C368484)) | 30 | 5,17 $ |
| SEND, OUTPUT, XLR | Neutrik NC3MAH ([C5154126](https://jlcpcb.com/partdetail/C5154126)), Kunststoffgehäuse, Kontakt G getrennt von Pin 1 | 1892 | 2,05 $ |
| SEND, OUTPUT, Klinke | Neutrik NMJ6HFD2-AU ([C368491](https://jlcpcb.com/partdetail/C368491)), dieselbe Buchse wie jetzt, nur vergoldet | 87 | 3,72 $ |

- **Idee:** Kombi- und XLR-Buchsen sitzen hinten auf der Hauptplatine, die Klinkenbuchsen auf einer kleinen zweiten Platine dahinter. Ein fertiges Steckkabel verbindet beide.
- **Zu klären:** ob alles in die Box passt, ob JLCPCB über den Rand stehende Buchsen annimmt, und die Kosten. Bestückung auf beiden Seiten geht nur mit „Standard“, das verlangt mindestens 70 × 70 mm, also Randstreifen.

## Idee: Schalter für Stereo-Geräte

Noch nicht gezeichnet und nicht gerechnet. Ein kleiner Schalter MONO / STEREO soll die Probleme mit [Stereo-Geräten](3_Geraete.md#stereo-ausgänge) lösen, ohne Adapter und ohne Strom.

| Wo | Was der Schalter macht | Nachteil |
|---|---|---|
| INPUT, RETURN | mischt links und rechts über zwei Widerstände zu Mono | leiser, Leitung nicht mehr symmetrisch, kann eher brummen |
| SEND, OUTPUT | gibt denselben Ton auf links und rechts, nicht mehr umgedreht | wie oben |

- **Der Ton bleibt Mono.** Echtes Stereo braucht zwei Boxen oder eine doppelte Schaltung.
- **Zu klären:** Platz auf Front und Platine, Brummen, und was bei falscher Stellung passiert.

## Idee: Gitarreneingang mit Strom

Noch nicht gezeichnet. Mikrofon und Line bleiben passiv, nur der Gitarreneingang braucht Strom.

- **Zweck:** E-Gitarre und E-Bass ohne externe DI-Box anschließen.
- **Schaltung:** Operationsverstärker oder JFET mit etwa 1 MΩ Eingangswiderstand und symmetrischem Ausgang.
- **Anschluss:** eigene 6,3-mm-Klinkenbuchse, weil INPUT für passive Gitarren zu niederohmig ist.
- **Umschaltung:** zwischen INPUT und Gitarreneingang. Ohne Strom funktioniert INPUT unverändert.
- **Strom:** 9-V-Netzteil über Hohlstecker 5,5 × 2,1 mm, mit isoliertem Ausgang pro Box gegen Masseschleifen. Eine Batterie ist wegen des Platzes nicht vorgesehen.
- **Kosten:** geschätzt 4 bis 6 € pro Box zusätzlich, ohne Netzteil.
- **Gehäuse:** wird größer als jetzt.
- **Nicht enthalten:** Kopfhörerausgang. Er bräuchte einen eigenen Verstärker mit mehr Strom.

Ein passiver Übertrager wäre die Lösung ohne Strom, ist aber zu teuer und zu groß.
