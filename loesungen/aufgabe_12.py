zeit = df["zeitstempel"].reset_index(drop=True)      # liegt schon zeitlich sortiert vor
luecke = zeit.diff()                                 # Abstand zur jeweils vorigen Zeile
groesste = luecke.nlargest(2)

ende = zeit[groesste.index[0]]
beginn = zeit[groesste.index[0] - 1]
dauer, zweite = groesste.iloc[0], groesste.iloc[1]

# Dasselbe Uhrzeitfenster an den 4 gleichen Wochentagen davor und danach
vergleich = {}
for wochen in [-4, -3, -2, -1, 1, 2, 3, 4]:
    versatz = pd.Timedelta(weeks=wochen)
    im_fenster = umsatz["zeitstempel"].between(beginn + versatz, ende + versatz)
    vergleich[str((beginn + versatz).date())] = umsatz.loc[im_fenster, "cent"].sum() / 100
entgangen = sum(vergleich.values()) / len(vergleich)

print(f"{beginn} bis {ende}, Dauer {dauer}, zweitlängste Lücke {zweite}")
print(pd.Series(vergleich))
print(f"Geschätzt entgangen: {entgangen:.2f} Euro")
