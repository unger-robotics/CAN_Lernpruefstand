**Spannungen und Leistungen aus Fluke-Messungen bei PWM**

Die Messung im Gleichspannungsbereich V⎓/DC bei laufender PWM ist bestätigt. Die gemeldeten Spannungen werden als zeitliche Mittelwerte ausgewertet. Der Leuchtzeitanteil von 50 % stammt aus der bereitgestellten Firmware. Für die Berechnung werden rechteckige, stabile Verläufe mit vernachlässigbaren Schaltübergängen und Leckströmen angenommen. Fluke-Modell, genaue Messunsicherheit und gegebenenfalls ungerundete Anzeigen sind weiterhin unbekannt.

**Messdaten – vom Nutzer mitgeteilt.** Der Messpunkt mit $2{,}5\,\mathrm{V}$ wurde ausdrücklich als Anode bestätigt. Die Anode liegt zwischen dem 3,9-kΩ-Widerstand und der LED; die Kathode ist mit D0 verbunden.

| Messgröße                     | Bezug beziehungsweise Messstrecke             |     Mitgeteilter Wert |
|-------------------------------|-----------------------------------------------|----------------------:|
| Versorgung $U_\mathrm{VCC}$   | 3V3 gegen GND                                 | $3{,}296\,\mathrm{V}$ |
| Anodenspannung $U_\mathrm{A}$ | LED-Anode gegen GND                           |   $2{,}5\,\mathrm{V}$ |
| Widerstandsspannung $U_{R_1}$ | Über dem 3,9-kΩ-Widerstand, von VCC zur Anode |  $0{,}75\,\mathrm{V}$ |
| LED-Spannung $U_\mathrm{LED}$ | Über der LED, von Anode zu Kathode            |  $0{,}85\,\mathrm{V}$ |

Die folgenden Rechnungen verwenden diese Anzeigen als zeitliche Mittelwerte, gekennzeichnet durch einen Überstrich. Die angegebenen Nachkommastellen beschreiben die Mitteilung; daraus folgt keine bekannte Messunsicherheit.

**Kathode und D0 gegen Masse.** Die LED-Spannung ist die Differenz zwischen Anode und Kathode:

$$
\overline U_\mathrm{LED}=\overline U_\mathrm{A}-\overline U_\mathrm{K}.
$$

Damit folgt aus den beiden gemeldeten LED-Messungen:

$$
\boxed{\overline U_\mathrm{K}=\overline U_\mathrm{D0}
=2{,}5\,\mathrm{V}-0{,}85\,\mathrm{V}=1{,}65\,\mathrm{V}}
$$

Für eine ideale PWM mit 50 % HIGH-Zeit, HIGH gleich VCC und LOW gleich 0 V wäre zu erwarten:

$$
\overline U_\mathrm{D0,Modell}
=0{,}5\cdot3{,}296\,\mathrm{V}+0{,}5\cdot0\,\mathrm{V}
=1{,}648\,\mathrm{V}.
$$

Die rechnerischen $1{,}65\,\mathrm{V}$ liegen nahe bei diesem Modellwert. Sie sind aus den Messangaben abgeleitet; eine separate Messung von D0 gegen GND wurde noch nicht mitgeteilt.

**Flussspannung während der Leuchtphase.** Unter der zusätzlichen Annahme, dass die Spannung über der LED in der HIGH-Phase ungefähr 0 V ist, gilt bei 50 % Leuchtzeit:

$$
\overline U_\mathrm{LED}=0{,}5\,U_\mathrm{F}+0{,}5\cdot0\,\mathrm{V}.
$$

$$
\boxed{U_\mathrm{F}\approx\frac{0{,}85\,\mathrm{V}}{0{,}5}=1{,}70\,\mathrm{V}}
$$

Die $0{,}85\,\mathrm{V}$ werden damit als Mittelwert über beide PWM-Phasen eingeordnet. Die etwa $1{,}70\,\mathrm{V}$ während des Leitens sind aus dem Modell erschlossen, nicht direkt als Momentanwert gemessen. Der früher verwendete Wert von $1{,}9\,\mathrm{V}$ war eine Annahme aus der README.

Mit idealisiertem D0-LOW bei 0 V wechselt die Anode in diesem Modell zwischen ungefähr $1{,}70\,\mathrm{V}$ beim Leuchten und $3{,}296\,\mathrm{V}$ bei ausgeschalteter LED. Ihr Mittelwert wäre:

$$
\overline U_\mathrm{A,Modell}
=0{,}5\cdot1{,}70\,\mathrm{V}+0{,}5\cdot3{,}296\,\mathrm{V}
=2{,}498\,\mathrm{V}\approx2{,}5\,\mathrm{V}.
$$

**Konsistenzprüfung am 3,9-kΩ-Widerstand.** Aus Versorgung und mitgeteilter Anodenspannung ergibt sich:

$$
\overline U_{R_1,\mathrm{aus\ Knoten}}
=3{,}296\,\mathrm{V}-2{,}5\,\mathrm{V}
=0{,}796\,\mathrm{V}.
$$

Gemeldet wurden direkt über dem Widerstand $0{,}75\,\mathrm{V}$. Die Differenz beträgt:

$$
\boxed{\Delta U=0{,}796\,\mathrm{V}-0{,}750\,\mathrm{V}=0{,}046\,\mathrm{V}=46\,\mathrm{mV}}
$$

Umgekehrt ergeben Versorgung und direkt gemeldeter Widerstandsabfall für die Anode:

$$
\overline U_\mathrm{A}=3{,}296\,\mathrm{V}-0{,}750\,\mathrm{V}=2{,}546\,\mathrm{V}.
$$

Dieser Wert lässt sich auf eine Nachkommastelle zu $2{,}5\,\mathrm{V}$ runden. Eine gerundete Mitteilung kann die Differenz daher erklären; ob tatsächlich gerundet wurde, ist offen. Bei als exakt behandelten Anzeigen sind die Angaben nicht vollständig konsistent. Ohne vollständige, ungerundete Anzeigen und Gerätespezifikation lässt sich die Abweichung keiner Ursache sicher zuordnen und nicht als innerhalb oder außerhalb einer Messgerätetoleranz bewerten.

Aus dem direkt gemeldeten Widerstandsabfall und dem nominalen Widerstand folgt bedingt der mittlere LED-Strom:

$$
\overline I_\mathrm{LED}
=\frac{0{,}75\,\mathrm{V}}{3900\,\Omega}
\approx0{,}192\,\mathrm{mA}.
$$

Bei 50 % Leuchtzeit und vernachlässigbarem Strom in der Aus-Phase entspräche das während der Leuchtphase ungefähr $0{,}385\,\mathrm{mA}$. Diese Stromrechnung verwendet den direkt gemeldeten Widerstandsabfall; sie beseitigt die Differenz zwischen den Spannungsangaben nicht.

**10-kΩ-Zweig mit der gemeldeten Versorgung.** Für diesen Widerstand liegt noch kein neuer Messwert vor. Bei gedrücktem Taster wäre idealisiert $U_{R_2}\approx3{,}296\,\mathrm{V}$ und bei offenem Taster $U_{R_2}\approx0\,\mathrm{V}$ zu erwarten. Der Strom bei gedrücktem Taster wäre:

$$
I_{R_2}=\frac{3{,}296\,\mathrm{V}}{10\,000\,\Omega}
=0{,}3296\,\mathrm{mA}.
$$

Messbereich V⎓/DC und laufende PWM wurden bestätigt. Für eine genauere Konsistenzprüfung fehlen gegebenenfalls die ungerundeten Anzeigen und die Gerätespezifikation. Eine zusätzliche Messung von D0 gegen GND sollte unter diesen Annahmen ungefähr $1{,}65\,\mathrm{V}$ ergeben.

**Leistung aus den bestätigten DC-Messwerten.** Die Rechnung verwendet $\overline U_{R_1}=0{,}75\,\mathrm{V}$ direkt über dem Widerstand und $\overline U_\mathrm{LED}=0{,}85\,\mathrm{V}$ direkt über der LED. Der Leuchtzeitanteil beträgt gemäß Firmware $D=0{,}5$; er bezeichnet hier die LOW-Zeit an D0. Angenommen werden rechteckige, während der jeweiligen Phase konstante Verläufe, vernachlässigbare Schaltübergänge und vernachlässigbarer LED-Strom während der Aus-Phase. Widerstände werden mit ihren Nennwerten angesetzt. Die Leistungswerte sind Näherungswerte aus diesem Modell, keine direkte Leistungsmessung.

Bei PWM ist die mittlere elektrische Leistung der Mittelwert des momentanen Produkts:

$$
\overline P=\frac{1}{T}\int_0^T u(t)\,i(t)\,\mathrm{d}t.
$$

Während der Leuchtphase liegen Spannung und Strom gleichzeitig an. Bei vernachlässigbarer Leistung in der Aus-Phase gilt deshalb:

$$
\boxed{\overline P=D\,U_\mathrm{an}\,I_\mathrm{an}}
$$

Für den LED-Zweig werden zuerst die Werte während der Leuchtphase aus den DC-Mittelwerten bestimmt:

$$
U_{R_1,\mathrm{an}}=\frac{\overline U_{R_1}}{D}
=\frac{0{,}75\,\mathrm{V}}{0{,}5}=1{,}50\,\mathrm{V}
$$

$$
U_{\mathrm{LED,an}}\approx\frac{\overline U_\mathrm{LED}}{D}
=\frac{0{,}85\,\mathrm{V}}{0{,}5}=1{,}70\,\mathrm{V}
$$

$$
I_\mathrm{an}=\frac{1{,}50\,\mathrm{V}}{3900\,\Omega}
\approx0{,}3846\,\mathrm{mA},
\qquad
\overline I=D\,I_\mathrm{an}\approx0{,}1923\,\mathrm{mA}.
$$

**Am 3,9-kΩ-Widerstand** wird die elektrische Leistung in Wärme umgesetzt. Während der Leuchtphase gilt:

$$
P_{R_1,\mathrm{an}}
=\frac{(1{,}50\,\mathrm{V})^2}{3900\,\Omega}
\approx0{,}5769\,\mathrm{mW}.
$$

Über eine gesamte PWM-Periode ergibt sich:

$$
\boxed{\overline P_{R_1}=0{,}5\cdot0{,}5769\,\mathrm{mW}
\approx0{,}288\,\mathrm{mW}}
$$

Direkt mit dem gemessenen Spannungsmittelwert lässt sich dasselbe Ergebnis schreiben als:

$$
\overline P_{R_1}=\frac{\overline U_{R_1}^{\,2}}{D\,R_1}
=\frac{(0{,}75\,\mathrm{V})^2}{0{,}5\cdot3900\,\Omega}
\approx0{,}288\,\mathrm{mW}.
$$

Der Effektivwert $U_\mathrm{eff}$ ist die Gleichspannung, die am Widerstand dieselbe mittlere Wärmeleistung erzeugen würde. Für diese rechteckige Spannung wäre $U_{R_1,\mathrm{eff}}=U_{R_1,\mathrm{an}}\sqrt D\approx1{,}061\,\mathrm{V}$. Damit gilt ebenfalls $\overline P_{R_1}=U_{R_1,\mathrm{eff}}^2/R_1$. Der DC-Mittelwert von 0,75 V und der Effektivwert erfüllen unterschiedliche Aufgaben.

**An der roten LED** beträgt die aufgenommene elektrische Leistung während der Leuchtphase:

$$
P_{\mathrm{LED,an}}
=U_{\mathrm{LED,an}}\,I_\mathrm{an}
\approx1{,}70\,\mathrm{V}\cdot0{,}3846\,\mathrm{mA}
\approx0{,}6538\,\mathrm{mW}.
$$

Der Mittelwert über die PWM-Periode beträgt:

$$
\boxed{\overline P_\mathrm{LED}=0{,}5\cdot0{,}6538\,\mathrm{mW}
\approx0{,}327\,\mathrm{mW}}
$$

Dieser Wert beschreibt die elektrische Leistungsaufnahme der LED. Für ihre optische Strahlungsleistung wäre zusätzlich der Wirkungsgrad erforderlich.

**Am 10-kΩ-Pull-up** liegt bei gedrücktem Taster während beider PWM-Phasen näherungsweise die volle Versorgungsspannung. Deshalb beträgt seine Leistung durchgehend:

$$
\boxed{P_{R_2,\mathrm{gedrückt}}
=\frac{(3{,}296\,\mathrm{V})^2}{10\,000\,\Omega}
\approx1{,}086\,\mathrm{mW}}
$$

Bei offenem Taster gilt unter Vernachlässigung des Eingangsstroms:

$$
P_{R_2,\mathrm{offen}}\approx0\,\mathrm{mW}.
$$

Die 50-%-PWM steuert den LED-Zweig. Der geschlossene Taster hält seinen eigenen Zweig während der gesamten Tastendauer eingeschaltet; deshalb wird die Pull-up-Leistung für diesen Betriebszustand mit keinem PWM-Faktor reduziert.

| Bauteil, Taster gehalten      | Leistung bei D0 LOW / LED an | Leistung bei D0 HIGH / LED aus | Mittlere Leistung bei 50-%-PWM |
|-------------------------------|-----------------------------:|-------------------------------:|-------------------------------:|
| $R_1=3{,}9\,\mathrm{k}\Omega$ |       $0{,}577\,\mathrm{mW}$ |        $\approx0\,\mathrm{mW}$ |         $0{,}288\,\mathrm{mW}$ |
| Rote LED, elektrisch          |       $0{,}654\,\mathrm{mW}$ |        $\approx0\,\mathrm{mW}$ |         $0{,}327\,\mathrm{mW}$ |
| $R_2=10\,\mathrm{k}\Omega$    |       $1{,}086\,\mathrm{mW}$ |         $1{,}086\,\mathrm{mW}$ |         $1{,}086\,\mathrm{mW}$ |

Die mittlere Leistung dieser drei Bauteile beträgt bei gehaltenem Taster mit den ungerundeten Rechenwerten:

$$
\boxed{\overline P_{R_1+\mathrm{LED}+R_2}\approx1{,}70\,\mathrm{mW}}
$$

Der Eigenbedarf des XIAO-Boards und die Verluste des GPIO-Ausgangstreibers kommen zusätzlich hinzu. Im normalen Tasterbetrieb liegen die Leistungen dieser drei Bauteile nach dem Loslassen und nach Ablauf der Entprellung näherungsweise bei null.

**Warum das Produkt der DC-Anzeigen hier einen anderen Wert liefert.** Für zwei synchrone Rechteckverläufe mit Nullwert in der Aus-Phase gilt:

$$
\overline U\,\overline I=D^2\,U_\mathrm{an}\,I_\mathrm{an},
\qquad
\overline P=D\,U_\mathrm{an}\,I_\mathrm{an}.
$$

Somit ist $\overline P=\overline U\,\overline I/D$. Bei $D=0{,}5$ ergibt das Produkt der beiden Mittelwerte nur die Hälfte der tatsächlichen mittleren Leistung im Rechteckmodell: am R1 rund $0{,}144\,\mathrm{mW}$ statt $0{,}288\,\mathrm{mW}$ und an der LED rund $0{,}163\,\mathrm{mW}$ statt $0{,}327\,\mathrm{mW}$.

**Grenze der Leistungsbilanz.** Die Leistungsrechnung verwendet bewusst den direkt über R1 gemeldeten Wert von 0,75 V. Die bereits festgestellte Differenz von 46 mV zwischen den Spannungsangaben bleibt bestehen. Aus $U_\mathrm{VCC}\,\overline I_\mathrm{LED}$ folgt für die Leistungsaufnahme des LED-Strompfads etwa $0{,}634\,\mathrm{mW}$, während sich für R1 und LED zusammen etwa $0{,}615\,\mathrm{mW}$ ergeben. Die rechnerische Differenz von etwa $0{,}018\,\mathrm{mW}$ ist mit diesen Angaben keine separat nachgewiesene GPIO-Verlustleistung. Nichtideale Ausgangspegel und Mess- beziehungsweise Rundungseinflüsse lassen sich daraus noch nicht trennen.


Quelle der Messdaten: Nutzerangaben in dieser Unterhaltung, einschließlich der Bestätigung „2,5 V an der Anode“ sowie der Messung im Gleichspannungsbereich V⎓/DC bei laufender PWM. PWM-Konfiguration: bereitgestellte `main(2).cpp`, 1 kHz und 50 % Leuchtzeit. Die Auswertung verwendet Maschenregel, Mittelwertbildung, ohmsches Gesetz und die Definition der elektrischen Leistung; sie enthält keine gerätespezifische Genauigkeitsbehauptung.

---

**Ursprüngliche Modellrechnung vor den gemeldeten Messungen: 3,3 V Versorgung und angenommene LED-Flussspannung 1,9 V.**


**Welche Spannungen fallen am 3,9-kΩ-Widerstand, an der roten LED und am 10-kΩ-Widerstand ab?**

Grundlage ist die gezeigte XIAO-ESP32S3-Schaltung im normalen Tasterbetrieb. Alle Bauteilspannungen sind die Potentialdifferenz zwischen den beiden Anschlüssen des jeweiligen Bauteils. Pinspannungen beziehen sich auf GND, also Masse mit $0\,\mathrm{V}$.

**Annahmen:** Die Versorgung beträgt $U_\mathrm{V}=3{,}3\,\mathrm{V}$. LOW wird idealisiert mit $0\,\mathrm{V}$ und HIGH mit $3{,}3\,\mathrm{V}$ angesetzt. Für die rote LED gilt während des Leitens die in der README angenommene Flussspannung $U_\mathrm{F}\approx1{,}9\,\mathrm{V}$. Sie hängt bei der realen LED vom Strom, vom Bauteil und von der Temperatur ab. Eingangs-, Leckströme und Schaltübergänge werden vernachlässigt. Die Ergebnisse sind theoretisch hergeleitet, nicht gemessen.

**LED-Zweig: D0 ist LOW – die LED leuchtet.**

Die Maschenregel besagt: Die Spannungsabfälle entlang des Strompfads ergeben zusammen die Versorgungsspannung.

$$
U_\mathrm{V}=U_{R_1}+U_\mathrm{LED}+U_\mathrm{D0}
$$

Mit $R_1=3{,}9\,\mathrm{k}\Omega$ und $U_\mathrm{D0}=0\,\mathrm{V}$ folgt:

$$
\boxed{U_{R_1}=3{,}3\,\mathrm{V}-1{,}9\,\mathrm{V}-0\,\mathrm{V}=1{,}4\,\mathrm{V}}
$$

$$
\boxed{U_\mathrm{LED}\approx1{,}9\,\mathrm{V}}
$$

Zur Kontrolle ergibt das ohmsche Gesetz für den Strom durch Widerstand und LED:

$$
I_\mathrm{LED}=\frac{U_{R_1}}{R_1}
=\frac{1{,}4\,\mathrm{V}}{3900\,\Omega}
\approx0{,}359\,\mathrm{mA}.
$$

**LED-Zweig: D0 ist HIGH – die LED ist aus.**

Beide Enden des gesamten LED-Zweigs liegen auf ungefähr $3{,}3\,\mathrm{V}$. Es fließt näherungsweise kein Strom. Damit gilt:

$$
\boxed{U_{R_1}\approx0\,\mathrm{V},\qquad U_\mathrm{LED}\approx0\,\mathrm{V}}
$$

Die angenommene Flussspannung von $1{,}9\,\mathrm{V}$ gilt für die leitende LED.

**Tasterzweig: Spannung am 10-kΩ-Widerstand.**

Der Pull-up-Widerstand $R_2=10\,\mathrm{k}\Omega$ verbindet D1 mit der Versorgung. Seine Spannung beträgt:

$$
U_{R_2}=U_\mathrm{V}-U_\mathrm{D1}.
$$

Bei offenem Taster hält R2 den Eingang D1 auf HIGH:

$$
\boxed{U_{R_2,\mathrm{offen}}=3{,}3\,\mathrm{V}-3{,}3\,\mathrm{V}=0\,\mathrm{V}}
$$

Bei gedrücktem Taster verbindet der Kontakt D1 mit Masse:

$$
\boxed{U_{R_2,\text{gedrückt}}=3{,}3\,\mathrm{V}-0\,\mathrm{V}=3{,}3\,\mathrm{V}}
$$

Der Strom durch R2 und den geschlossenen Taster beträgt dann:

$$
I_{R_2}=\frac{3{,}3\,\mathrm{V}}{10\,000\,\Omega}
=0{,}33\,\mathrm{mA}.
$$

**Bei gedrücktem Taster läuft D0 mit PWM und 50 % LOW-Zeit.** PWM bedeutet Pulsweitenmodulation: D0 wechselt periodisch zwischen HIGH und LOW. Die Tabelle zeigt die idealisierten Spannungen über den Bauteilen nach dem Einschwingen und der Entprellung.

| Betriebszustand                       | Am $3{,}9\,\mathrm{k}\Omega$ |    An der roten LED | Am $10\,\mathrm{k}\Omega$ |
|---------------------------------------|-----------------------------:|--------------------:|--------------------------:|
| Taster offen; D0 dauerhaft HIGH       |              $0\,\mathrm{V}$ |     $0\,\mathrm{V}$ |           $0\,\mathrm{V}$ |
| Taster gedrückt; D0 in der LOW-Phase  |          $1{,}4\,\mathrm{V}$ | $1{,}9\,\mathrm{V}$ |       $3{,}3\,\mathrm{V}$ |
| Taster gedrückt; D0 in der HIGH-Phase |              $0\,\mathrm{V}$ |     $0\,\mathrm{V}$ |       $3{,}3\,\mathrm{V}$ |

Bei $1\,\mathrm{kHz}$ dauert eine Periode $1\,\mathrm{ms}$; die LED leitet davon $0{,}5\,\mathrm{ms}$. Der zeitliche Mittelwert einer Spannung ist bei 50 % LOW-Zeit:

$$
\overline U=0{,}5\,U_{\text{LOW-Phase}}+0{,}5\,U_{\text{HIGH-Phase}}.
$$

Damit ergeben sich bei gedrücktem Taster:

$$
\boxed{\overline U_{R_1}=0{,}5\cdot1{,}4\,\mathrm{V}+0{,}5\cdot0\,\mathrm{V}=0{,}70\,\mathrm{V}}
$$

$$
\boxed{\overline U_\mathrm{LED}=0{,}5\cdot1{,}9\,\mathrm{V}+0{,}5\cdot0\,\mathrm{V}=0{,}95\,\mathrm{V}}
$$

Die $0{,}95\,\mathrm{V}$ beschreiben den zeitlichen Mittelwert. Während jeder Leuchtphase liegen weiterhin ungefähr $1{,}9\,\mathrm{V}$ über der LED. Am 10-kΩ-Widerstand bleiben während des Tastendrucks durchgehend $3{,}3\,\mathrm{V}$ liegen.

