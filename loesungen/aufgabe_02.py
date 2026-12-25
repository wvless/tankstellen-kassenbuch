# 1. Vollständig doppelte Zeilen entfernen
anzahl_doppelt = roh.duplicated().sum()
df = roh.drop_duplicates().copy()

# 2. Kategorien vereinheitlichen: Leerzeichen weg, klein schreiben, auf den richtigen Namen abbilden
KATEGORIEN = ["Kraftstoff", "Shop-Getränke", "Snacks", "Tabak", "Bistro",
              "Autowäsche", "Autozubehör", "Zeitschriften"]
RICHTIG = {name.lower(): name for name in KATEGORIEN}

sauber = df["kategorie"].str.strip().str.lower().map(RICHTIG)
# Leere Kategorien (Kassenbewegungen) sind kein Schreibfehler, deshalb notna()
anzahl_falsch = (df["kategorie"].notna() & (df["kategorie"] != sauber)).sum()
df["kategorie"] = sauber

# 3. Fehlende Zahlungsart: "first" liefert je Beleg den ersten nicht leeren Wert
fehlte = df["zahlungsart"].isna()
aus_beleg = df.groupby("beleg_nr")["zahlungsart"].transform("first")
df["zahlungsart"] = df["zahlungsart"].fillna(aus_beleg)

anzahl_unbekannt = df["zahlungsart"].isna().sum()
anzahl_ergaenzt = fehlte.sum() - anzahl_unbekannt
df["zahlungsart"] = df["zahlungsart"].fillna("Unbekannt")

print(f"{anzahl_doppelt} Duplikate, {anzahl_falsch} falsche Kategorien")
print(f"Zahlungsart: {fehlte.sum()} fehlten, {anzahl_ergaenzt} ergänzt, {anzahl_unbekannt} unbekannt")
print(f"{len(df)} Zeilen am Ende")

# 4. Hilfstabellen, die alle weiteren Aufgaben benutzen
df["cent"] = (df["betrag"] * 100).round().astype("int64")    # ganze Cent: Summen ohne Rundungsfehler
verkauf = df[df["vorgang"] == "Verkauf"]                      # eine Zeile je Position
belege = verkauf.drop_duplicates("beleg_nr")                  # eine Zeile je Verkaufsbeleg
umsatz = df[df["vorgang"].isin(["Verkauf", "Storno"])]        # Grundlage für jeden "Umsatz"
