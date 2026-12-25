def megabyte(df):
    # deep=True zählt auch den Inhalt der Texte mit, nicht nur die Verweise darauf
    return df.memory_usage(deep=True).sum() / 1e6

# Naiv: pandas rät die Datentypen selbst
naiv = pd.read_csv(PFAD, sep=";")

# Sparsam: wenige verschiedene Texte -> category, Zahlen so klein wie möglich
typen = {
    "buchungs_id": "int32", "beleg_nr": "int32", "kasse": "int8",
    "kassierer_id": "category", "vorgang": "category", "artikel": "category",
    "kategorie": "category", "menge": "float32", "einheit": "category",
    "einzelpreis": "float32", "rabatt": "float32", "betrag": "float32",
    "mwst_satz": "float32",      # float, weil Felder leer sein können
    "zahlungsart": "category", "kundennummer": "category", "bonuspunkte": "int16",
}
sparsam = pd.read_csv(PFAD, sep=";", dtype=typen, parse_dates=["zeitstempel"])

zeilen, spalten = naiv.shape
mb_naiv, mb_sparsam = megabyte(naiv), megabyte(sparsam)

# In Excel belegt die Kopfzeile eine der 1.048.576 Zeilen
excel_verlust = zeilen - (1_048_576 - 1)

print(f"{zeilen} Zeilen, {spalten} Spalten")
print(f"naiv {mb_naiv:.1f} MB, sparsam {mb_sparsam:.1f} MB")
print(f"In Excel fehlen {excel_verlust} Zeilen")
