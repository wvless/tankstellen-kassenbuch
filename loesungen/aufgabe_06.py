e5 = verkauf[verkauf["artikel"] == "Super E5"]
preis = e5.groupby(e5["zeitstempel"].dt.hour)["einzelpreis"].mean()

stunde_guenstig, stunde_teuer = preis.idxmin(), preis.idxmax()
differenz = preis.max() - preis.min()

print(preis.round(4))
print(f"Günstigste Stunde: {stunde_guenstig} Uhr ({preis.min():.4f} Euro)")
print(f"Teuerste Stunde:   {stunde_teuer} Uhr ({preis.max():.4f} Euro)")
print(f"Differenz {differenz * 100:.2f} Cent, bei 50 Litern {differenz * 50:.2f} Euro")
