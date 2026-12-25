def tagesart(datum):
    # dayofweek: Montag = 0 ... Sonntag = 6
    return np.where(datum.dt.dayofweek < 5, "Mo-Fr", "Sa/So")

stunde = belege["zeitstempel"].dt.hour
anzahl = belege.groupby([stunde, tagesart(belege["zeitstempel"])]).size().unstack()

# Durch die Zahl der Tage teilen, sonst gewinnt Mo-Fr schon wegen der 5 statt 2 Tage
tage = pd.Series(belege["zeitstempel"].dt.normalize().unique())
tage_je_art = pd.Series(tagesart(tage)).value_counts()
je_stunde = anzahl / tage_je_art

print(je_stunde.round(2))
print("Stärkste Stunde:", je_stunde.idxmax().to_dict())
