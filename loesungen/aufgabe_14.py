import time
import tracemalloc

SPALTEN = ["buchungs_id", "vorgang", "kategorie", "betrag"]

def auswerten(teil):
    """Umsatz je Kategorie in ganzen Cent, Regeln wie in Aufgabe 2 und 3."""
    teil = teil[teil["vorgang"].isin(["Verkauf", "Storno"])]
    kategorie = teil["kategorie"].str.strip().str.lower().map(RICHTIG)
    return (teil["betrag"] * 100).round().astype("int64").groupby(kategorie).sum()

def am_stueck(spalten=None):
    return auswerten(pd.read_csv(PFAD, sep=";", usecols=spalten).drop_duplicates())

def in_chunks():
    summe = pd.Series(0, index=sorted(KATEGORIEN))
    letzte_id = 0
    for chunk in pd.read_csv(PFAD, sep=";", usecols=SPALTEN, chunksize=200_000):
        # Die Datei ist nach buchungs_id sortiert. Darum genügt es, sich die letzte Nummer
        # zu merken, um Duplikate auch über die Chunk-Grenze hinweg zu erkennen.
        assert chunk["buchungs_id"].is_monotonic_increasing
        chunk = chunk[chunk["buchungs_id"] > letzte_id].drop_duplicates("buchungs_id")
        if len(chunk):
            letzte_id = chunk["buchungs_id"].iloc[-1]
            summe = summe.add(auswerten(chunk), fill_value=0)
    return summe.astype("int64")

def messen(funktion, *argumente):
    # Zeit und Speicher getrennt messen, weil tracemalloc selbst bremst
    start = time.perf_counter()
    ergebnis = funktion(*argumente)
    sekunden = time.perf_counter() - start
    tracemalloc.start()
    funktion(*argumente)
    spitze = tracemalloc.get_traced_memory()[1] / 1e6
    tracemalloc.stop()
    return ergebnis, sekunden, spitze

varianten = {
    "am Stück, alle Spalten": messen(am_stueck),
    "am Stück, 4 Spalten": messen(am_stueck, SPALTEN),
    "in Chunks, 4 Spalten": messen(in_chunks),
}
for name, (ergebnis, sekunden, spitze) in varianten.items():
    print(f"{name}: {sekunden:.1f} s, Spitze {spitze:.0f} MB")

# Auf den Cent gleich mit Aufgabe 3?
soll = umsatz.groupby("kategorie")["cent"].sum()
stimmt = all((ergebnis.sort_index() == soll.sort_index()).all() for ergebnis, _, _ in varianten.values())
print(varianten["in Chunks, 4 Spalten"][0] / 100)
print("Stimmt mit Aufgabe 3 überein:", stimmt)
