# Anteil der Belege mit Karte: der Mittelwert von True/False ist genau der Anteil der True
hat_karte = belege["kundennummer"].notna()
anteil_je_jahr = hat_karte.groupby(belege["zeitstempel"].dt.year).mean() * 100

# Durchschnittlicher Belegwert mit (True) und ohne (False) Karte
summe = verkauf.groupby(verkauf["kundennummer"].notna())["cent"].sum() / 100
belegwert = summe / hat_karte.value_counts()

# Umsatzanteil der stärksten 20 % der Kunden (groupby lässt Zeilen ohne Kundennummer weg)
je_kunde = umsatz.groupby("kundennummer")["cent"].sum().sort_values(ascending=False)
anzahl_top = len(je_kunde) // 5
anteil_top = je_kunde.head(anzahl_top).sum() / je_kunde.sum() * 100

# Punktesieger ohne den Ausreißer (Kundennummer mit den meisten Belegen, siehe Aufgabe 11)
ausreisser = belege["kundennummer"].value_counts().idxmax()
punkte = df.groupby("kundennummer")["bonuspunkte"].sum().drop(ausreisser)
punktesieger = punkte.idxmax()

print(anteil_je_jahr.round(2))
print(belegwert.round(2))
print(f"{len(je_kunde)} Kunden, die stärksten {anzahl_top} bringen {anteil_top:.2f} %")
print(f"Meiste Punkte: {punktesieger} mit {punkte.max()}")
