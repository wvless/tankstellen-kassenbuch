import numpy as np
import pandas as pd

# Pfad anpassen, unter Windows z. B. r"C:\Daten\kassenbuch_tankstelle.csv.gz"
PFAD = "../docs/kassenbuch_tankstelle.csv.gz"

roh = pd.read_csv(PFAD, sep=";", parse_dates=["zeitstempel"])
print(roh.shape)
print(roh.head())
