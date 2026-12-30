# Alternativen und Ideen

## Verworfene Lösungen

### Pegel

| Alternative | Warum nicht gewählt |
|---|---|
| Lautstärke nur am Bearbeitungsgerät einstellen | hängt vom Gerät ab, bei Software mehr Rauschen |
| Einfaches Poti nur hinter COARSE −20 dB (bis V20) | FINE hatte bei COARSE 0 dB keine Wirkung, zwischen 0 und −20 dB gab es keine Zwischenwerte |
| Doppelpoti 2 × 10 kΩ, je ein Regler pro Leitung (V21) | echte 0 dB und gleichmäßiger Regelweg, aber die Hälften sind nie gleich: bis ca. 70 µV Brummrest statt ca. 3 µV |
| Doppelpoti mit 2 × 5 kΩ | etwas feiner einstellbar, in dieser Bauform aber nicht im Handel gefunden |
| Aktiver Verstärker | braucht Strom, DRY bei Stromausfall wäre aufwendiger |
| PAD-Schalter an den angeschlossenen Geräten statt SW5 | zwei Schalter pro Gerätewechsel, danach RETURN LEVEL neu einstellen |
| Dritte Stufe MID (bis V8.1) | unnötig, brauchte einen schwer erhältlichen Schalter |
| COARSE oben mit −4 dB (V14, V15) | ein Gerät ohne Verstärkung wäre immer zu leise |

### FINE: wie der Pegel eingestellt wird

Gewählt ist ein einfaches Poti quer zwischen Pin 2 und 3, weil möglichst wenig Brummen wichtiger war als exakt 0 dB. Die Abwägung steht im [Konzept V22](7_Konzept_V22.md).

| Lösung | Brummen | Stufenlos | Echte 0 dB | Nachteile |
|---|---|---|---|---|
| **Einfaches Poti quer (V22)** | sehr gering | ja | nein, −3 dB | Bereich um −10 bis −20 dB nur grob einstellbar |
| Querpoti mit Schalter FINE ON / OFF | sehr gering | ja | ja, bei OFF | dreipoliger Schalter, mehr Platz, nur etwa 1,5 dB Gewinn |
| Doppelpoti (V21), Hälften ausgesucht | gering | ja | ja | jedes Poti ausmessen, etwa das Zwei- bis Siebenfache an Brummrest |
| Einfaches Poti in nur einer Leitung | stark | ja | fast | macht die Leitungen ungleich |
| Stufenschalter mit festen Widerständen | sehr gering | nein | ja | groß, viele Widerstände |
| Aktive Schaltung | sehr gering | ja | ja | braucht Strom |
| Übertrager an SEND und RETURN | am geringsten, trennt die Masse | ja | fast | teuer und groß, lässt sich aber extern dazustecken |

### Masse

| Alternative | Warum nicht gewählt |
|---|---|
| Direkt verbunden | eine Masseschleife kann brummen |
| Ganz offen | kein gemeinsamer Bezug bei Geräten ohne Schutzleiter, Schirm gegen Funk schlechter |
| Nur Kondensator | bei 50 Hz kein gemeinsamer Bezug |
| Nur Widerstand | Schirm gegen Funk nur teilweise wirksam |
| Schalter GND/LIFT (V5) | muss von Hand gestellt werden, bei mehreren Boxen überall gleich |
| Übertrager | trennt am besten, kostet für acht Stück aber ca. 83 € (NTE1) bis 495 € (NTL1) |

### Schalter und Schutz

| Alternative | Warum nicht gewählt |
|---|---|
| Große Kippschalter mit Silberkontakten (bis V15) | Silber kann bei Mikrofonpegel mit der Zeit knacken, größer und höher |
| Goldschalter Multicomp Pro 2MD1T2B2M2RE (bis V21) | gut, bei JLCPCB am 30.12.2026 aber mit Bestand 0, müsste man selbst einlöten |
| Ultraminiatur Dailywell 2UD1T1A1M2RES | auf Lager, aber nur 10,8 mm hoch: Der Hebel reicht nicht durch die Front |
| Poti Bourns PTV09A-4020F-A502 (C5848780), von JLCPCB bestückt | 5 kΩ logarithmisch, am 30.12.2026 aber Bestand 0, nur per Vorbestellung ab 10 Stück |
| Poti Alpha RD901F-40-15R1-A5K mit R18 und R19 150 Ω | regelt bei COARSE −20 dB etwas feiner und endet rechts bei −2 dB, müsste man aber selbst kaufen und einlöten. Passt weiterhin auf die Platine |
| Doppelpoti ALPS RK09L12D0A1T (C470488), beide Hälften parallel | elektrisch wie 5 kΩ logarithmisch, 1.116 auf Lager. Braucht aber ein 9,5-mm-Loch und einen Schlitz in der Front, die Achse steht 18 mm heraus |
| Lineare 5-kΩ-Potis (ALPS RK09K, auf Lager) | fast der ganze Regelbereich liegt auf dem ersten Zehntel des Drehwegs |
| Kein Schutz gegen 48 V (bis V13) | ein Kondensatormikrofon auf einem anderen Kanal setzt alle vier Kanäle unter Spannung |
| Kondensatoren nur an RETURN (V14) | schützen nur dieses Gerät, das Umschalten knallt weiter |
| Schalter vertieft einbauen | mit dem Finger schwer zu bedienen, aus Blech aufwendig |
| Schiebeschalter | Stellung schlechter zu sehen |

## Änderungen seit V16

| Version | Änderung |
|---|---|
| V17 | Leiterbahnen neu verlegt |
| V18 | Schutz gegen Entladung bei 48 V (D5 bis D8, R14 bis R17), stärkere Dioden D1 bis D4, Gehäusekontakt an H1 |
| V19 | Drehung der Elkos in der Bestückungsdatei korrigiert, stoßfeste Widerstände R14 bis R17, Gehäusemodell und Tests |
| V20 | INPUT und RETURN LEVEL weiter auseinander, neue Front mit DRY und WET |
| V21 | FINE wirkt immer, stufenlos von 0 bis −40 dB (Doppelpoti), INPUT neu beschriftet, Gehäuse 68 statt 66 mm tief |
| V22 | FINE als einfaches Poti quer zwischen den Leitungen (−3 bis −37 dB), R1 und R2 10 kΩ, R18 und R19 neu, R3 und R5 entfallen, C2 bis C5 werden nachgemessen, kleinere Goldschalter und ein Poti, die JLCPCB bestückt |

## Idee: Gitarreneingang mit Strom

Noch nicht gezeichnet. Mikrofon und Line bleiben passiv, nur der Gitarreneingang braucht Strom.

- **Zweck:** E-Gitarre und E-Bass ohne externe DI-Box anschließen.
- **Schaltung:** Operationsverstärker oder JFET mit etwa 1 MΩ Eingangswiderstand und symmetrischem Ausgang.
- **Anschluss:** eigene 6,3-mm-Klinkenbuchse, weil INPUT für passive Gitarren zu niederohmig ist.
- **Umschaltung:** zwischen INPUT und Gitarreneingang. Ohne Strom funktioniert INPUT unverändert.
- **Strom:** 9-V-Netzteil über Hohlstecker 5,5 × 2,1 mm, mit isoliertem Ausgang pro Box gegen Masseschleifen. Eine Batterie ist wegen des Platzes nicht vorgesehen.
- **Kosten:** geschätzt 4 bis 6 € pro Box zusätzlich, ohne Netzteil.
- **Gehäuse:** wird größer als 60 × 70 × 68 mm.
- **Nicht enthalten:** Kopfhörerausgang. Er bräuchte einen eigenen Verstärker mit mehr Strom.

Ein passiver Übertrager wäre die Lösung ohne Strom, ist aber zu teuer und zu groß.
