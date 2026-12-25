anzahl_belege = len(belege)

# Jeder Artikel zählt je Beleg nur einmal, auch wenn er zweimal gebucht wurde
korb = verkauf[["beleg_nr", "artikel"]].drop_duplicates()
haeufigkeit = korb["artikel"].value_counts()

# Tabelle mit sich selbst verbinden: ergibt alle Artikelpaare innerhalb eines Belegs
paare = korb.merge(korb, on="beleg_nr", suffixes=("_a", "_b"))
paare = paare[paare["artikel_a"] < paare["artikel_b"]]     # jedes Paar nur einmal, nie mit sich selbst
paare = paare.groupby(["artikel_a", "artikel_b"]).size().reset_index(name="gemeinsam")
paare = paare[paare["gemeinsam"] >= 1000]

# Lift = P(A und B) / (P(A) * P(B))
p_ab = paare["gemeinsam"] / anzahl_belege
p_a = paare["artikel_a"].map(haeufigkeit) / anzahl_belege
p_b = paare["artikel_b"].map(haeufigkeit) / anzahl_belege
paare["lift"] = p_ab / (p_a * p_b)

top5 = paare.sort_values("lift", ascending=False).head(5)
print(len(paare), "Paare mit mindestens 1.000 gemeinsamen Belegen")
print(top5.round(3))
