jahr = umsatz["zeitstempel"].dt.year
gruppe = umsatz["kategorie"].eq("Kraftstoff").map({True: "Kraftstoff", False: "Alles andere"})

jahressumme = umsatz.groupby([jahr, gruppe])["cent"].sum().unstack() / 100

# Wie viele Kalendertage stecken je Jahr wirklich in den Daten?
tage_je_jahr = umsatz["zeitstempel"].dt.normalize().drop_duplicates().dt.year.value_counts()

pro_tag = jahressumme.div(tage_je_jahr, axis=0)      # zeilenweise durch die Tage des Jahres teilen
pro_tag["Gesamt"] = pro_tag.sum(axis=1)

print(tage_je_jahr.sort_index())
print(jahressumme.round(2))
print(pro_tag.round(2))
