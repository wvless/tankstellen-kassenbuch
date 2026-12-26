# Kassenbuch einer Tankstelle

Ein blätterbares Übungsbuch für Python und pandas: 14 Aufgaben mit erklärten Befehlen, Tipps, Ergebnissen und Lösungscode zu 1,35 Millionen Kassenzeilen.

**[Buch aufschlagen](https://wvless.github.io/tankstellen-kassenbuch/)** · **[Interaktive Demo](https://wvless.github.io/tankstellen-kassenbuch/demo.html)** · **[Daten laden (21 MB)](https://github.com/wvless/tankstellen-kassenbuch/raw/main/docs/kassenbuch_tankstelle.csv.gz)**

[![Umschlag des Aufgabenbuchs mit gezeichneter Tankstelle](docs/bilder/umschlag.png)](https://wvless.github.io/tankstellen-kassenbuch/)

Die Tankstelle, ihre Kassierer und ihre Kunden sind erfunden, alle Daten sind künstlich erzeugt.

## Worum es geht

Eine Tankstelle führt fast drei Jahre lang Kassenbuch, vom 01.01.2024 bis 30.11.2026. Darin stehen Kraftstoff, Kaffee und Autowäschen, Stornos, Bankeinzahlungen und die Punkte der Bonuskunden. Excel kann die Datei nicht mehr vollständig öffnen, pandas schon.

In den Daten stecken echte Zusammenhänge, absichtliche Fehler und einige Auffälligkeiten, die du selbst finden sollst.

## Die Aufgaben

| Stufe | Aufgaben |
|---|---|
| 1. Einstieg | Einlesen und Speicher, Bereinigen, Umsatz nach Kategorie, Umsatz pro Tag im Jahresvergleich |
| 2. Zusammenhänge | Stoßzeiten, Günstig tanken, Bargeldbestand, Bonusprogramm, Warenkorb |
| 3. Detektiv und Machine Learning | Storno-Detektiv, Bonuskarten-Detektiv, Kassenausfall, Tagesgeschäft vorhersagen, Big Data ohne genug RAM |

Zu jeder Aufgabe gibt es vier zugeklappte Felder: Werkzeuge, Tipp, Ergebnis und Lösungscode. Die Werkzeuge erklären jeden Befehl an einer winzigen Tabelle, ohne den Lösungsweg zu verraten. Du kannst also erst selbst rechnen und dann vergleichen.

![Doppelseite aus dem Buch: links die Aufgabe, rechts Werkzeuge, Tipp, Ergebnis und Lösungscode](docs/bilder/aufgabe.png)

## Loslegen

1. [`kassenbuch_tankstelle.csv.gz`](https://github.com/wvless/tankstellen-kassenbuch/raw/main/docs/kassenbuch_tankstelle.csv.gz) herunterladen. Entpacken ist nicht nötig.
2. Pakete installieren: `pip install -r requirements.txt`
3. Einlesen und mit Aufgabe 1 anfangen:

```python
import pandas as pd

roh = pd.read_csv("kassenbuch_tankstelle.csv.gz", sep=";", parse_dates=["zeitstempel"])
print(roh.shape)  # (1352694, 17)
```

Naiv eingelesen belegt die Tabelle gut 720 MB Arbeitsspeicher. Mit 8 GB RAM klappt alles bequem.

Eine Zeile ist eine Position auf einem Kassenbon. Positionen desselben Einkaufs teilen sich die `beleg_nr`. Alle 17 Spalten und die Rechenregeln erklärt das Buch auf der Seite „Die Daten“.

## Die Demo

[![Demo mit Preistafel, Uhrzeitregler und Umsatz je Kategorie](docs/bilder/demo.png)](https://wvless.github.io/tankstellen-kassenbuch/demo.html)

Dreh an der Uhr und sieh, wie sich Preise und Betrieb über den Tag ändern. Darunter filterst du den Umsatz nach Jahr und Kategorie und ziehst Kassenbons aus den Daten.

## Was wo liegt

| Ordner | Inhalt |
|---|---|
| `docs/` | Buch, Demo und Daten. Das ist auch die veröffentlichte Webseite |
| `loesungen/` | Lösungscode je Aufgabe. `python alle.py` führt im Ordner alles nacheinander aus |
| `generator/` | Skript, das die Daten erzeugt, samt genauer Beschreibung |

> **Achtung, Spoiler:** `loesungen/` und `generator/` verraten die Auflösung der Detektiv-Aufgaben.

`python generator/generate.py` schreibt die ungepackte CSV (157 MB) in den aktuellen Ordner. Der Zufallsstartwert ist fest, darum kommen jedes Mal dieselben Daten heraus. Andere numpy-Versionen können davon abweichen.

Gerechnet und geprüft wurde mit Python 3.13, pandas 3.0, numpy 2.5 und scikit-learn 1.9.

## Lizenz

- Code: [MIT](LICENSE)
- Aufgabentexte, Zeichnungen und Daten: [CC BY 4.0](LICENSE-INHALTE.md)
- Schrift Barlow: [SIL Open Font License](docs/OFL-Barlow.txt)

Entstanden mit Unterstützung von Claude (KI). Fehler gefunden? Schreib gern ein Issue.
