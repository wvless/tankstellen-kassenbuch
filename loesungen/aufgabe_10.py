# Nur Barzahlungen, eine Zeile je Beleg, dazu Schicht und Monat
bar = df[(df["zahlungsart"] == "Bar") & df["vorgang"].isin(["Verkauf", "Storno"])]
bar = bar.drop_duplicates("beleg_nr").copy()
stunde = bar["zeitstempel"].dt.hour
bar["schicht"] = np.where((stunde >= 22) | (stunde < 6), "Nacht", "Tag")
bar["monat"] = bar["zeitstempel"].dt.strftime("%Y-%m")

def stornoquote(daten, spalten):
    zahl = daten.groupby(spalten + ["vorgang"]).size().unstack(fill_value=0)
    return zahl["Storno"] / zahl["Verkauf"] * 100

quote = stornoquote(bar, ["kassierer_id", "schicht"]).unstack()
auffaellig = quote["Nacht"].idxmax()

# Verlauf: nur Nachtschichten, der Auffällige gegen alle anderen
nacht = bar[bar["schicht"] == "Nacht"]
ist_er = nacht["kassierer_id"] == auffaellig
verlauf = pd.DataFrame({
    "auffaellig": stornoquote(nacht[ist_er], ["monat"]),
    "uebrige": stornoquote(nacht[~ist_er], ["monat"]),
})
# "Auffällig" heißt hier: mehr als 5 % in einem Monat, die übrigen liegen weit darunter
ab_monat = verlauf.index[verlauf["auffaellig"] > 5][0]

print(quote.round(2))
print(verlauf.round(2))
print(f"Auffällig: {auffaellig}, ab {ab_monat}")
