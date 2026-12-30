# Pegel

Wie laut das Signal in jeder Stellung ankommt und wie man DRY und WET angleicht. Welche Stellung zu welchem Gerät gehört, steht unter [Geräte](3_Geraete.md).

Gerechnet mit den [Annahmen](1_Anforderungen.md#annahmen) A6 (Mikrofoneingang), A8 (Quelle) und A9 (Poti). Alle Stellungen stehen im [Testbericht](../5_Tests/Ergebnisse/ergebnis_schaltung.md).

## RETURN LEVEL: COARSE und FINE

| COARSE | FINE links | FINE Viertel | FINE Mitte | FINE rechts | Für |
|---|---|---|---|---|---|
| 0 dB | −37 dB oder leiser | −10 dB | −5 dB | −2,6 dB | Geräte mit Mikrofonpegel, Line durchleiten |
| −20 dB | −66 dB oder leiser | −36 dB | −27 dB | −20,4 dB | Pedale und Line-Geräte, OUTPUT an einem Mikrofoneingang |

An einem Line-Eingang mit 10 kΩ sind es ganz rechts etwa −1,3 dB und −15 dB.

Der ganze Regelweg in dB:

| Drehweg FINE | 0 % | 5 % | 10 % | 25 % | 50 % | 75 % | 100 % |
|---|---|---|---|---|---|---|---|
| COARSE 0 dB | −37,7 | −37,7 | −20,7 | −10,3 | −5,0 | −3,1 | −2,6 |
| COARSE −20 dB | −66,4 | −66,4 | −48,8 | −36,0 | −27,0 | −22,0 | −20,4 |

## WET so laut machen wie DRY

1. Bei Pedalen und Line-Geräten mit COARSE −20 dB und FINE ganz links beginnen.
2. FINE nach rechts drehen, bis WET so laut ist wie DRY.
3. Reicht es ganz rechts nicht: FINE wieder nach links, COARSE auf 0 dB und neu angleichen.

## Wie fein sich FINE einstellen lässt

FINE hat keine Rasten. Rechts regelt es am feinsten, ganz links am gröbsten.

| | COARSE 0 dB | COARSE −20 dB |
|---|---|---|
| Größter Schritt je 2° Drehung | 1,8 dB | 2,5 dB |
| Typischer Bereich | −10 bis −20 dB liegen auf nur etwa 11 bis 26 % des Drehwegs | −34 bis −40 dB (Line-Gerät an Mikrofoneingang) liegen auf etwa 21 bis 28 % des Drehwegs |
| Wird grob | mehr als etwa 15 dB leiser | um −50 dB |

- **Wird es zu grob:** das Gerät an RETURN an seinem Ausgangsregler leiser stellen.
- **Ganz am Anfang und Ende:** Auf den ersten und letzten etwa 5 % des Drehwegs ändert sich nichts.
- **Warum nicht feiner?** Das ist der Preis für das [geringe Brummen](9_Brummen.md#fine-und-brummen).

## Last an RETURN

Die Last (Impedanz) sagt, wie viel Strom das Gerät an RETURN liefern muss. **Weniger Ohm bedeutet mehr Arbeit.** Wird es zu viel, klingt der Ton leiser, dünner oder verzerrt.

- **FINE nach links** senkt die Impedanz.
- **COARSE −20 dB** hebt sie stark an.

| COARSE | FINE | Impedanz (gerechnet) |
|---|---|---|
| 0 dB | −10 dB | etwa 950 Ω |
| 0 dB | −20 dB | etwa 680 Ω |
| 0 dB | ganz links | 600 Ω, tiefer geht es nicht |
| −20 dB | beliebig | über 20 kΩ |

Was das für die Geräte bedeutet:

| Gerät an RETURN | Kommt mit 600 Ω zurecht? | Folge |
|---|---|---|
| Line-Gerät, Interface | ja, wenn es dafür ausgelegt ist | FINE lässt sich auch bei COARSE 0 dB ganz benutzen. Verlangt das Datenblatt mehr Ohm: COARSE −20 dB |
| Pedal, Cinch-Ausgang, Röhrengerät | nein, sie haben innen oft selbst 1 kΩ und mehr | über 8 dB leiser und weniger Bass |

Die passende Stellung für jedes Gerät steht unter [An RETURN](3_Geraete.md#an-return).

## Höchster Pegel an RETURN

Bei COARSE 0 dB und FINE in der linken Hälfte nicht dauerhaft lauter als +4 dBu (üblicher Profi-Line-Pegel).

- **Grund:** Weit links fließt der Strom nur durch einen kleinen Teil der Widerstandsbahn, sie kann sonst verschleißen.
- **Unkritisch:** kurze Spitzen und COARSE −20 dB.

## Was sich nicht ausgleichen lässt

- Bei SEND ON hängt die Quelle an zwei Eingängen und wird etwas leiser, bei Mikrofonen etwa 0,4 bis 1,3 dB, bei Mikrofonen mit 300 bis 600 Ω bis etwa 2,4 dB.
- WET ist auch bei FINE ganz rechts etwa 1,5 dB leiser als DRY. Ausgleich am Ausgangsregler des Geräts an RETURN.

## INPUT

| Stellung | Dämpfung | Beispiel |
|---|---|---|
| 0 dB | höchstens ca. 1 dB | 3 mV bleiben ca. 3 mV |
| −34 dB, LINE → MIC | ca. 34 dB | aus 0,3 V werden ca. 6 mV |

Fein eingestellt wird mit GAIN an den angeschlossenen Geräten.
