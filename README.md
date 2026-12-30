# Verschiedene Gegner: welcher Einsatzplan für zwei Sorten? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-gegnertypen-demo.streamlit.app/)**

Demo der Linie „Kontrollen gegen Beobachter“ in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Die Frage, was das Festlegen eines zufälligen Einsatzplans gegen **eine** Sorte bringt, steht in [`kontrollspiel-demo`](https://github.com/sebastianhanisch-net/kontrollspiel-demo); hier kommen **mehrere Sorten** dazu. Weitere Demos der Linie: [`kontrollplaene-demo`](https://github.com/sebastianhanisch-net/kontrollplaene-demo), [`streifen-im-netz-demo`](https://github.com/sebastianhanisch-net/streifen-im-netz-demo), [`wenige-tage-beobachtet-demo`](https://github.com/sebastianhanisch-net/wenige-tage-beobachtet-demo), [`kontrollansagen-demo`](https://github.com/sebastianhanisch-net/kontrollansagen-demo).

## Kernfrage

*Braucht man den Einsatzplan, der beide Sorten Gegner mit ihren Anteilen einrechnet, oder genügt eine einfache Regel?*

**Im gebauten Beispiel genügt oft eine einfache Regel; welche, hängt am Anteil und an der Verschiedenheit.** In 63 der 99 Einstellungen liegt die bessere der zwei Regeln höchstens 0,1 Euro je Tag hinter dem gemeinsamen Plan, in 48 ist sie gleichauf. In den Reglerstufen (Anteil in 5-%-Schritten, Verschiedenheit in 0,1-Schritten) liegt der gemeinsame Plan höchstens 0,51 Euro je Tag vor der jeweils besseren Regel (bei 25 % und voller Verschiedenheit). In den Schritten 10, 20, 30, 40, 50 % allein sind es höchstens 0,35 Euro. Dazwischen (30 % zweite Sorte, volle Verschiedenheit) bringt der gemeinsame Plan −5,81 gegen −6,12 (höchster Gewinn) und −6,67 (Einzelsorte), liegt also 0,30 Euro je Tag vor beiden Regeln. In Zufallsfällen mit zwei Sorten und zufälligen Anteilen ist der Median des Vorsprungs viel kleiner als im Beispiel, bei gleichen Anteilen nicht; mit fünf Sorten (zufällige Anteile) ist er größer als mit zwei (Zahlen unten). Negative Zahlen sind Schaden: je näher an 0, desto besser.

## Modell

Ein Kontrollteam, fünf Linien, Strafe 10 Euro, Folgeschaden 0,5; alle Zahlen sind erfunden. Sorte 1 gewinnt je Linie 9, 7, 5, 4, 2 Euro, Sorte 2 2, 4, 5, 7, 9 Euro (umgekehrte Reihenfolge). Bei „Verschiedenheit“ δ unter 1 gewinnt Sorte 2 je Linie (1 − δ) mal Sorte 1 plus δ mal die umgekehrte Reihenfolge.

Der Betreiber legt je Linie eine Kontrollwahrscheinlichkeit fest (zusammen höchstens 1). Jede Sorte kennt sie genau, aber nicht den heutigen Plan, und wählt die Linie mit dem größten Nutzen (Gewinn ohne Kontrolle, minus Strafe bei Kontrolle) oder verzichtet; bei Gleichstand (Abstand bis 10⁻⁷ Euro) wählt sie zugunsten des Betreibers. Der Betreiber erhält bei Kontrolle die Strafe und verliert sonst das 1,5-Fache des Gewinns. Welche Sorte kommt, ist am Tag nicht erkennbar; die Anteile sind dem Betreiber bekannt.

Drei Pläne:

1. **Gemeinsamer Plan:** ein gemischt-ganzzahliges Programm, das beide Sorten mit ihren Anteilen einrechnet (Gegnerbedingung mit w = a · c ausmultipliziert, ohne große Hilfskonstante).
2. **Bester Einzelsorten-Plan:** unter allen Plänen, die gegen irgendeine einzelne Sorte optimal sind, der mit dem höchsten Wert auf der Mischung.
3. **Höchster Gewinn je Linie:** plant wie für eine Sorte mit dem größten Gewinn beider je Linie, ohne die Anteile.

Gibt es mehrere optimale Pläne, zählt der mit der größten Wahrscheinlichkeit auf Linie A, dann B und so weiter (beim Einzelsorten-Plan außerdem die kleinere Sortennummer). Die vollständige Formulierung steht im Expander „📐 Mathematische Formulierung“ der App.

## Befunde (gemessen, nicht bewiesen)

Alle Werte in Euro je Tag. Sie gelten für die genannten Annahmen und sind Messungen an diesen Instanzen, keine Sätze.

### Beispiel bei voller Verschiedenheit

| Anteil Sorte 2 | gemeinsam | bester Einzelsorten-Plan | höchster Gewinn | vor der besseren Regel |
|---|---|---|---|---|
| 10 % | −4,72 | −4,72 | −6,12 | 0,00 |
| 20 % | −5,40 | −5,69 | −6,12 | 0,29 |
| 30 % | −5,81 | −6,67 | −6,12 | 0,30 |
| 40 % | −6,12 | −7,64 | −6,12 | 0,00 |
| 50 % | −6,12 | −8,62 | −6,12 | 0,00 |

Bei 10 % genügt der Einzelsorten-Plan bei jeder Verschiedenheit. Bei 40, 45 und 50 % und voller Verschiedenheit genügt der höchste Gewinn. Auch bei etwas kleinerer Verschiedenheit genügt er noch: in den Reglerstufen bei 40 % ab δ = 0,9, bei 45 % ab 0,6, bei 50 % ab 0,5. Darunter (außer bei δ = 0) genügt er nicht: bei 40 % liegt der gemeinsame Plan dort bis zu 0,21 Euro vor beiden Regeln. Ohne Verschiedenheit (δ = 0) bringen alle drei Pläne −3,74 Euro; die Gleichverteilung −8,80.

### Vorsprung vor der besseren Regel über die Verschiedenheit

| Anteil Sorte 2 | δ 0,2 | δ 0,4 | δ 0,6 | δ 0,8 | δ 1 |
|---|---|---|---|---|---|
| 10 % | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| 15 % | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| 20 % | 0,00 | 0,00 | 0,05 | 0,16 | 0,29 |
| 25 % | 0,02 | 0,08 | 0,20 | 0,38 | 0,51 |
| 30 % | 0,07 | 0,18 | 0,35 | 0,33 | 0,30 |
| 35 % | 0,11 | 0,28 | 0,23 | 0,17 | 0,10 |
| 40 % | 0,16 | 0,21 | 0,11 | 0,01 | 0,00 |
| 45 % | 0,16 | 0,14 | 0,00 | 0,00 | 0,00 |
| 50 % | 0,12 | 0,06 | 0,00 | 0,00 | 0,00 |

### Wie typisch ist die umgekehrte Reihenfolge?

Alle 120 Reihenfolgen derselben fünf Gewinne als zweite Sorte, volle Verschiedenheit. Die Spalte „Rang“ ist der Platz der umgekehrten Reihenfolge (1 = größter Vorsprung vor beiden Regeln).

| Anteil Sorte 2 | vor beiden Regeln: Median / Maximum / Anteil bis 0,1 | nur vor dem Einzelsorten-Plan: Median / Maximum | Rang |
|---|---|---|---|
| 20 % | 0,00 / 0,47 / 73 % | 0,04 / 0,56 | 9 |
| 30 % | 0,14 / 0,95 / 43 % | 0,34 / 1,54 | 26 |
| 40 % | 0,07 / 0,75 / 54 % | 0,63 / 2,52 | 82 |
| 50 % | 0,13 / 0,67 / 48 % | 0,90 / 3,49 | 72 |

Das Beispiel ist also gebaut: Bei 20 % steht sie auf Rang 9 von 120, bei 40 und 50 % ist ihr Vorsprung vor beiden Regeln null.

### Zufallsfälle

100 Fälle je Zeile. Grundgewinne und eigene Gewinne jeder Sorte je Linie sind gleichverteilt zwischen 2 und 10 Euro, die Sorte ist die Mischung aus beiden (Verschiedenheit 0,25, 0,5 oder 1), die Anteile der Sorten sind zufällig (außer in der Zeile „je die Hälfte“). Diese Verschiedenheit ist anders gebaut als die des Beispiels.

| Sorten | Verschiedenheit | gemeinsam | Einzelsorte | höchster Gewinn | vor beiden Regeln: Mittel / Median / Maximum | bis 0,1 Vorsprung | vor Einzelsorte: Mittel / Median |
|---|---|---|---|---|---|---|---|
| 2 | 0,25 | −4,63 | −4,76 | −5,09 | 0,10 / 0,02 / 0,58 | 66 von 100 | 0,14 / 0,04 |
| 2 | 0,5 | −5,15 | −5,32 | −5,63 | 0,12 / 0,04 / 0,62 | 61 von 100 | 0,17 / 0,05 |
| 2 | 1 | −5,23 | −5,47 | −6,25 | 0,17 / 0,01 / 1,15 | 64 von 100 | 0,24 / 0,02 |
| 2 | 1, je die Hälfte | −5,73 | −6,44 | −6,23 | 0,39 / 0,32 / 1,21 | 25 von 100 | 0,71 / 0,69 |
| 3 | 0,25 | −4,91 | −5,07 | −5,52 | 0,15 / 0,09 / 0,71 | 51 von 100 | 0,17 / 0,11 |
| 3 | 0,5 | −5,40 | −5,65 | −6,12 | 0,21 / 0,15 / 1,10 | 40 von 100 | 0,25 / 0,16 |
| 3 | 1 | −5,90 | −6,28 | −7,12 | 0,33 / 0,24 / 1,42 | 33 von 100 | 0,39 / 0,25 |
| 5 | 0,25 | −5,02 | −5,20 | −5,69 | 0,17 / 0,12 / 0,94 | 41 von 100 | 0,18 / 0,12 |
| 5 | 0,5 | −5,56 | −5,80 | −6,36 | 0,23 / 0,19 / 0,83 | 34 von 100 | 0,25 / 0,21 |
| 5 | 1 | −6,67 | −7,13 | −7,91 | 0,43 / 0,38 / 1,46 | 19 von 100 | 0,46 / 0,39 |

Kurz: bei 2 Sorten liegt der Median des Vorsprungs zwischen 0,01 und 0,04 Euro, bei 5 Sorten zwischen 0,12 und 0,38 Euro. Die zufälligen Anteile gehen in diese Zahlen ein: In 17 bis 25 von 100 Fällen mit zwei Sorten hat die seltenere weniger als 10 %. Mit denselben Gewinnen (2 Sorten, Verschiedenheit 1), aber beiden Sorten je zur Hälfte, ist der Median 0,32 statt 0,01 Euro.

### Zwei Vergleichsgrößen

Könnte der Betreiber die Sorte vorab erkennen und für jede einzeln festlegen, läge das Ergebnis im Beispiel zwischen −3,58 und −4,05 Euro je Tag; diese Wahl hat er nicht. Für die nach Anteilen gemittelten Gewinne zu planen, ist im Beispiel in keiner der 99 Einstellungen besser als beide einfachen Regeln, in den Zufallsfällen in 9 von 900 Fällen.

### Von Hand nachrechenbar

Drei Linien, ein Team, Sorte 1 gewinnt 10, 10, 0 Euro, Sorte 2 gewinnt 0, 10, 10. Die Regel „höchster Gewinn“ ist bei gleichen Anteilen optimal (−20/3), der Einzelsorten-Plan bringt −15/2; bei einem Fünftel der zweiten Sorte ist es umgekehrt (−3 gegen −20/3). Jede der zwei Regeln ist in einem Fall richtig und im anderen nicht.

## Methodik

- **Rechenweg der Demo:** das gemischt-ganzzahlige Programm mit HiGHS über `scipy`, die Werte mit dem linearen Programm des gefundenen Antwortprofils nachgerechnet. Die Pläne selbst (mit der Gleichstandsregel) berechnet eine Aufzählung der Ecken je Antwortprofil ohne Löser: Sie liegen auf den Gleichständen der Gegner, und schon ein um 10⁻⁷ Euro schlechterer Plan kann eine Sorte auf eine andere Linie schieben.
- **Orakel (`tests/test_oracle_*.py`, an Stichproben):** Aufzählung aller Antwortprofile mit je einem linearen Programm in anderer Form (ohne ganzzahliges Programm) und dieselbe Aufzählung mit eigenem Simplex in Brüchen (`tests/exact_lp.py`, ohne Löser). Für 30 % und volle Verschiedenheit liegen 2000 Zufallspläne nicht über dem gemeinsamen Plan.
- **Exakte Pläne (`tests/test_exact_plans.py`):** In allen Zufallsfällen und Reihenfolgen wird der Wert von „höchster Gewinn“ (in den Zufallsfällen auch der gemittelten Gewinne) mit einer Niveaugleichung in Brüchen nachgerechnet. In allen 99 Einstellungen des Beispiels ergibt die Bewertung jedes gespeicherten Plans nach Definition den gespeicherten Wert, und dieser stimmt mit dem linearen Programm überein.
- **Vorgerechnet:** alle Einstellungen der App stehen in `data/` mit dem Hash des Rechencodes (`tools/make_data.py`); die Zufallsfälle entstehen aus SplitMix64-Strömen. Die Tests rechnen Stichproben neu (Toleranz 10⁻⁶).

## Ehrliche Grenzen

| Annahme | Was das bedeutet |
|---|---|
| Fünf Linien, ein Team, jede Linie darf an jedem Tag kontrolliert werden | Schichten, Fahrwege und andere Vorgaben an den Einsatzplan sind nicht abgebildet. |
| Die Sorten unterscheiden sich nur im Gewinn je Linie | Damit auch im Schaden (1,5 mal Gewinn); die Strafe ist für alle gleich. |
| Der Betreiber kennt die Gewinne und die Anteile genau | Ungenau bekannte Gewinne sind eine andere Frage. |
| Bei Gleichstand wählt der Gegner zugunsten des Betreibers | Die Pläne liegen auf Gleichständen: Der Plan für die erste Sorte allein bringt gegen sie −3,74 Euro je Tag, bei Gleichstand zu Ungunsten des Betreibers nur −4,87. Eine passende winzige Verschiebung der Wahrscheinlichkeiten holt den Unterschied fast ganz zurück. |
| Der Gegner kennt die Kontrollwahrscheinlichkeiten genau | Wie es mit nur wenigen beobachteten Tagen aussieht, zeigt die Demo „Nur wenige Tage gesehen“. |
| Die Größe des Vorsprungs hängt an der Art der Verschiedenheit und am Anteil | Das Beispiel ist gebaut; zum Vergleich dient der Reiter „Viele Fälle“. |

Außerdem: Keine Daten echter Kontrollen. Die Befunde gelten für diese Instanzfamilien, nicht für jedes Spiel; bei zwei Sorten kann der Vorsprung in Einzelfällen deutlich größer als der Median sein (siehe Maximum in den Tabellen).

## Literatur

Keine der gelesenen Stellen vergleicht den gemeinsamen Plan mit einfachen Regeln; der Vergleich hier ist eine eigene Messung.

- V. Conitzer, T. Sandholm: Computing the optimal strategy to commit to, ACM Conference on Electronic Commerce 2006, S. 82–90 (Volltext gelesen): Gleichstand zugunsten dessen, der sich festlegt; ein lineares Programm je Antwort bei einer Sorte (Theorem 2); mit mehreren Sorten NP-schwer, schon mit zwei Wahlmöglichkeiten je Sorte (Theorem 7).
- P. Paruchuri, J. P. Pearce, J. Marecki, M. Tambe, F. Ordóñez, S. Kraus: Playing games for security: An efficient exact algorithm for solving Bayesian Stackelberg games, AAMAS 2008 (Volltext gelesen): DOBSS, ein gemischt-ganzzahliges Programm mit großer Konstante für Sorten mit bekannten Anteilen, dort bis 14 Sorten gemessen. Diese Demo verwendet eine andere Umformulierung der Gegnerbedingung.
- Z. Yin, A. X. Jiang, M. P. Johnson, M. Tambe, C. Kiekintveld, K. Leyton-Brown, T. Sandholm, J. P. Sullivan: TRUSTS: Scheduling randomized patrols for fare inspection in transit systems, Konferenzfassung 2012 (in Teilen gelesen): die bekannte Fahrkartenarbeit rechnet ein anderes Spiel, nämlich viele Fahrgäste, die je kaufen oder nicht und die Kontrollwahrscheinlichkeit genau kennen.

## Tests

**165 Tests**, gemessen rund 4,5 Minuten seriell auf Windows. Handrechnung an der Mini-Instanz, zwei Orakel, Verdikte an handgesetzten Werten, die Ergebniszahlen der README und der App-Texte (`test_claims.py`), exakte Pläne in allen Fällen, Messreihen mit Erzeuger-Hash, Presets, AppTest (jeder Regler durch alle Werte, Permalink, PDF), Layout, Footer, Laufzeit-Importe.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: zwei Reiter, Verdikte, PDF |
| `gtp_game.py` | Nutzen, beste Antwort, Beispiel- und Zufallsinstanzen |
| `gtp_solve.py` | die drei Pläne, Gleichstandsregel (Ecken je Antwortprofil) |
| `gtp_experiments.py` | Vorrechnen, Erzeuger-Hash, Laden |
| `gtp_evaluation.py` | Kennzahlen, Verdikte, Tabellenzeilen |
| `gtp_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `gtp_texts.py` | Einleitung, Erklärung, Grenzen, Formeln |
| `gtp_presets.py` | Permalink (Begrenzen), Presets |
| `gtp_layout.py` | Fester Kopf (Stylesheet) |
| `gtp_pdf_export.py` | PDF-Export (erst nach Klick) |
| `gtp_constants.py` | Gewinne, Regler-Werte, Farben, Presets |
| `gtp_rng.py` | SplitMix64 |
| `data/*.json` | vorgerechnete Werte mit Erzeuger-Hash |
| `tools/make_data.py` | rechnet `data/` neu; prüft die Beispielpläne nach Definition und den gemeinsamen Wert gegen die Aufzählung |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit-Bibliotheken, dazu pytest |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

- **Ungenau bekannte Gewinne oder Anteile:** eine andere Frage.
- **Schichten, Fahrwege und weitere Vorgaben an den Einsatzplan:** siehe `kontrollplaene-demo` und `streifen-im-netz-demo`.
- **Rechnen während der Bedienung:** alle Werte sind vorgerechnet; das ganzzahlige Programm liefe sonst bei jedem Reglerwechsel.
- **Planen für die gemittelten Gewinne als eigener Plan in der App:** nur als Vergleich im Fachteil.

## Lokal ausführen

```bash
pip install -r requirements.txt
streamlit run app.py --server.port 17833
```

Nach einer Änderung am Rechencode `python tools/make_data.py` ausführen (rund 10 Minuten, ein Kern); die App zeigt bis dahin eine Meldung.

## Tests ausführen

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

Gebaut mit Streamlit, Plotly, NumPy, SciPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
