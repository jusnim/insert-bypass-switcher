# Alternativen und Ideen

## Verworfene Lösungen

### Pegel

| Alternative | Warum nicht gewählt |
|---|---|
| Lautstärke nur am Bearbeitungsgerät einstellen | hängt vom Gerät ab, bei Software mehr Rauschen |
| Einfaches Poti nur hinter COARSE −20 dB (bis V20) | FINE hatte bei COARSE 0 dB keine Wirkung, zwischen 0 und −20 dB gab es keine Zwischenwerte |
| Einfaches Poti mit festen Widerständen davor | auch ganz rechts fehlen etwa 3 dB, echte 0 dB sind nicht möglich |
| Doppelpoti mit 2 × 5 kΩ | etwas feiner einstellbar, in dieser Bauform aber nicht im Handel gefunden |
| Aktiver Verstärker | braucht Strom, DRY bei Stromausfall wäre aufwendiger |
| PAD-Schalter an den angeschlossenen Geräten statt SW5 | zwei Schalter pro Gerätewechsel, danach RETURN LEVEL neu einstellen |
| Dritte Stufe MID (bis V8.1) | unnötig, brauchte einen schwer erhältlichen Schalter |
| COARSE oben mit −4 dB (V14, V15) | ein Gerät ohne Verstärkung wäre immer zu leise |

### FINE ohne den Nachteil des Doppelpotis

Gewählt ist das Doppelpoti, weil es als einzige einfache Lösung stufenlos ist und echte 0 dB erreicht. Der Preis ist eine etwas schwächere Brummunterdrückung, siehe [FINE und Brummen](2_Schaltung.md#fine-und-brummen). Andere Wege (die Variante mit einfachem Poti ist als [Konzept V22](7_Konzept_V22.md) ausgearbeitet):

| Lösung | Brummen | Stufenlos | Echte 0 dB | Aufwand und Nachteile |
|---|---|---|---|---|
| **Doppelpoti aussuchen** (empfohlen) | fast wie mit gleichen Hälften | ja | ja | etwa 5 Potis kaufen und messen, Platine bleibt |
| Einfaches Poti zwischen Pin 2 und 3 (Konzept V22) | Poti ohne Einfluss | ja | nein, ganz rechts etwa −2 dB | neue Platine, Bereich um −10 bis −20 dB nur grob einstellbar |
| Stufenschalter mit festen 1-%-Widerständen | sehr gering | **nein**, zum Beispiel 11 Stufen | ja | größer, viele Widerstände, neue Platine |
| Präzisions-Doppelpoti mit engem Gleichlauf | gering | ja | ja | teurer, meist größer. Passendes Modell nicht gesucht |
| Übertrager an RETURN | am geringsten, trennt auch die Masse | ja | fast | teuer und groß, siehe Masse |
| Aktive Schaltung | gering | ja | ja | braucht Strom |

**So sucht man das Poti aus**, vor dem Einlöten mit dem Multimeter:

1. Ganz links, in der Mitte und bei etwa drei Vierteln Drehung jeweils Stift 1 gegen 2 und Stift 4 gegen 5 messen. Nach der Drehung den Knopf nicht mehr bewegen.
2. Außerdem den Gesamtwert messen: Stift 1 gegen 3 und Stift 4 gegen 6.
3. Das Poti nehmen, bei dem die beiden Werte am nächsten beieinanderliegen, möglichst unter 5 % Unterschied.

Die Stiftnummern sind die der Platine: 1 bis 3 ist die Reihe weiter weg von der Achse, 4 bis 6 die Reihe näher daran, 1 und 4 jeweils links.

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
