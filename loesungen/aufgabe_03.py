umsatz_gesamt = umsatz["cent"].sum() / 100

je_kategorie = (umsatz.groupby("kategorie")["cent"].sum() / 100).to_frame("umsatz")
je_kategorie["anteil_prozent"] = je_kategorie["umsatz"] / umsatz_gesamt * 100
je_kategorie["positionen"] = verkauf["kategorie"].value_counts()   # wird über den Index zugeordnet
je_kategorie = je_kategorie.sort_values("umsatz", ascending=False)

print(f"Umsatz gesamt: {umsatz_gesamt:.2f} Euro")
print(je_kategorie.round(2))
print("Meiste Verkaufspositionen:", je_kategorie["positionen"].idxmax())
