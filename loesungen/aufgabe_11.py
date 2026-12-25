rangliste = belege["kundennummer"].value_counts()
nummer = rangliste.index[0]
abstand = rangliste.iloc[0] - rangliste.iloc[1]

seine = belege[belege["kundennummer"] == nummer]
je_kassierer = seine["kassierer_id"].value_counts(normalize=True) * 100
je_monat = seine["zeitstempel"].dt.strftime("%Y-%m").value_counts().sort_index()
erster_monat = je_monat.index[je_monat > 50][0]
je_tag = seine["zeitstempel"].dt.date.value_counts()

print(rangliste.head(3), "Abstand:", abstand)
print(je_kassierer.round(2))
print(je_monat)
print(f"Mehr als 50 Belege im Monat ab {erster_monat}, höchstens {je_tag.max()} an einem Tag ({je_tag.idxmax()})")
