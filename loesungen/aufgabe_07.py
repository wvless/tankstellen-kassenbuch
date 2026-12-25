# Alles, was die Barkasse berührt: Verkäufe, Stornos, Einzahlungen, Differenzen, Anfangsbestand
bar = df[df["zahlungsart"] == "Bar"].copy()
bar["bestand"] = bar["cent"].cumsum() / 100      # erst in ganzen Cent summieren, dann in Euro

endbestand = bar["bestand"].iloc[-1]
zeile_min = bar.loc[bar["bestand"].idxmin()]
zeile_max = bar.loc[bar["bestand"].idxmax()]
summe_differenzen = df.loc[df["vorgang"] == "Kassendifferenz", "cent"].sum() / 100

print(f"Endbestand {endbestand:.2f} Euro")
print(f"Minimum {zeile_min['bestand']:.2f} Euro am {zeile_min['zeitstempel']}")
print(f"Maximum {zeile_max['bestand']:.2f} Euro am {zeile_max['zeitstempel']}")
print(f"Summe der Kassendifferenzen {summe_differenzen:.2f} Euro")
