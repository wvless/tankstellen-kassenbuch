# So sind die Daten gebaut

> **Achtung, Spoiler:** Hier stehen die Datenfehler und die Auflösung der Detektiv-Aufgaben.

Synthetisch, eine fiktive Tankstelle, erzeugt von `generate.py` (Seed 2024, reproduzierbar). Ausgeliefert wird die Datei gepackt als `docs/kassenbuch_tankstelle.csv.gz`.

- Zeitraum 2024-01-01 bis 2026-11-30 (1.065 Tage), 24 h
- 1.352.694 Datenzeilen inkl. 1.500 Duplikaten, **1.351.194 nach Bereinigung**; 157,5 MB
- UTF-8 ohne BOM, Trennzeichen `;`, Dezimalpunkt, chronologisch sortiert, leere Felder = fehlend
- Einlesen: `pd.read_csv(pfad, sep=";", parse_dates=["zeitstempel"])`

## Spalten

| Spalte | Inhalt |
|---|---|
| buchungs_id | laufend ab 1, eindeutig nach Entfernen der Duplikate |
| beleg_nr | laufend ab 100001; mehrere Positionen teilen sich einen Beleg; Stornos und Kassenbewegungen haben eigene Nummern |
| zeitstempel | `YYYY-MM-DD HH:MM:SS`, Ortszeit ohne Zeitumstellung, je Beleg gleich |
| kasse | 1 oder 2; Kasse 2 nur 6 bis 22 Uhr |
| kassierer_id | M01 bis M08, 8-Tage-Schichtplan (Früh K1, Früh K2, Spät K1, Spät K2, Nacht, 3x frei), Wechsel 6/14/22 Uhr |
| vorgang | Verkauf 1.343.251, Storno 6.654, Bankeinzahlung 1.065, Kassendifferenz 223, Anfangsbestand 1 (ohne Duplikate) |
| artikel | 47 Artikel |
| kategorie | Kraftstoff, Shop-Getränke, Snacks, Tabak, Bistro, Autowäsche, Autozubehör, Zeitschriften |
| menge | Liter mit 2 Nachkommastellen oder Stück; bei Storno negativ |
| einheit | Liter / Stück |
| einzelpreis | Euro brutto, 3 Nachkommastellen; Kraftstoff auf ..9 und stündlich wechselnd, Shop +3 % je Jahreswechsel |
| rabatt | Euro; 10 % auf Autowäsche mit Bonuskarte, sonst 0.00; bei Storno negativ |
| betrag | Euro brutto mit Vorzeichen |
| mwst_satz | 19 oder 7 (7: Snacks, Zeitschriften, Backwaren/Brötchen) |
| zahlungsart | Bar, Girocard, Kreditkarte, Tankkarte, Mobile Payment; Tankkarte nur bei Belegen mit Kraftstoff |
| kundennummer | K100001 bis K106000 (nach Beitritt nummeriert), 5.727 davon kommen vor; leer ohne Karte |
| bonuspunkte | ganze Zahl; bei Storno negativ |

Kassenbewegungen haben leere artikel, kategorie, menge, einheit, einzelpreis, mwst_satz, kundennummer; rabatt 0.00, bonuspunkte 0, zahlungsart Bar, kasse 1. Wegen der Leerfelder liest pandas menge, einzelpreis und mwst_satz als float.

## Regeln

- `betrag = round(menge * einzelpreis, 2) - rabatt` gilt für Verkauf **und** Storno. Halbcent-Grenzfälle sind ausgeschlossen.
- Punkte: 1 je vollem Liter in der Kategorie Kraftstoff (auch AdBlue), 2 je vollem Euro betrag sonst, Tabak 0, ohne Kundennummer 0. Berechnung je Position, bei Storno mit negativem Vorzeichen (Betrag abrunden, dann Vorzeichen).
- Storno spiegelt genau eine Position eines Belegs 1 bis 12 Minuten später. Es gibt **keinen Verweis** auf den Originalbeleg. Kassierer ist, wer zum Stornozeitpunkt Dienst hat (Schichtwechsel möglich).
- Bargeldbestand = kumulierte Summe von betrag bei zahlungsart Bar, nach Entfernen der Duplikate, auf Cent runden. Start 500.00, Minimum 499.61, Maximum 12.729,12, Endbestand **707.92**. Es ist ein gemeinsamer Bestand für beide Kassen.
- Bankeinzahlung täglich zwischen 23:00 und 23:50, Vielfaches von 50 Euro. Kassendifferenz kurz davor, höchstens +/- 25 Euro.

## Datenfehler (absichtlich)

1. 1.500 vollständig doppelte Verkaufszeilen, gleiche buchungs_id, direkt hinter dem Original.
2. 4.044 Verkaufszeilen (0,3 %) mit abweichender kategorie: 1.327 GROSS, 1.345 mit Leerzeichen vorn, 1.372 hinten (ohne Duplikate). `str.strip()` allein reicht nicht; Kleinschreibung oder Zuordnung über artikel löst beides.
3. 2.671 Verkaufszeilen (0,2 %, ohne Duplikate) ohne zahlungsart. Die wahre Zahlungsart ist nie Bar. In Mehrpositionen-Belegen meist aus den anderen Zeilen des Belegs ergänzbar.

## Versteckte Besonderheiten

- **(a) Storno-Auffälligkeit: Kassierer M05**, ab **2025-09-01**, Barbelege. Quote = Bar-Stornobelege / Bar-Verkaufsbelege; Nacht = 22 bis 6 Uhr. M05 nachts ab Startdatum 24,2 % (337 / 1.393), vorher 0,3 %; tagsüber ab Startdatum 1,9 %, vorher 0,7 %. Alle anderen: 0,2 bis 1,1 %.
- **(b) Kundennummer K101418**, Kassierer **M02**, ab **2025-03-10**: M02 bucht rund 7 % seiner Belege ohne Karte auf diese Nummer. 2.641 Verkaufsbelege gesamt (Platz 2: K102004 mit 922), 2.618 davon ab Startdatum, davon 2.573 bei M02; bis zu 17 Belege an einem Tag. Die übrigen Belege sind normale Nutzung.
- **(c) Kassenausfall 2026-05-19 (Dienstag), 10:42 bis 15:17**: keine Buchung. Letzte davor 10:39:14, erste danach 15:20:14 (Lücke 4:41:00). Die nächstgrößte Lücke ist eine normale Nacht mit 2:05:27.

## Eingebaute Muster

- Werktag: Spitzen um 7 und 17 Uhr; Wochenende: Spitze um 10 bis 11 Uhr. Freitag am stärksten, Sonntag am schwächsten. Im Mittel 728 Belege/Tag. 24.12., 25.12. und 1.1. deutlich ruhiger; andere Feiertage nicht modelliert.
- Super E5: Stundenmittel 1,79 um 6 Uhr, 1,66 um 19 bis 20 Uhr. Langsamer Zufallstrend, Preis dämpft die Tankbelege etwas.
- Wetter (nicht in den Daten) steuert Getränke/Eis, Frostschutz/Eiskratzer; Autowäsche mit Spitze im März/April, nur 7 bis 21 Uhr.
- Warenkorb-Lift: Kaffee+Backware 2,47; Kraftstoff+Autowäsche 1,41.
- Belege mit Karte: 29 % (2024), 35 % (2025), 39 % (2026). Bar-Anteil sinkt, Mobile Payment steigt. Einen Bonuskunden prägt eine Stammsorte beim Kraftstoff.
- Shop-Umsatz wächst (Belege ohne Tanken ca. 6 % pro Jahr), Kraftstoffumsatz sinkt leicht. 2026 hat nur 11 Monate.
