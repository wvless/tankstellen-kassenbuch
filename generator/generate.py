"""Erzeugt ein synthetisches Tankstellen-Kassenbuch (Regeln: SCHEMA.md). Geld wird intern in ganzen Cent gerechnet."""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(2024)
OUT = "kassenbuch_tankstelle.csv"
START = pd.Timestamp("2024-01-01")
D = (pd.Timestamp("2026-11-30") - START).days + 1
DAY = 86400
tage = pd.date_range(START, periods=D)


def tag(datum):
    return (pd.Timestamp(datum) - START).days


def sek(zeit):
    return int((pd.Timestamp(zeit) - START).total_seconds())


# Versteckte Besonderheiten
STORNO_KASSIERER, STORNO_AB = 5, tag("2025-09-01")
KARTEN_KASSIERER, KARTEN_AB, KARTEN_KUNDE = 2, tag("2025-03-10"), 1417
AUSFALL = sek("2026-05-19 10:42:00"), sek("2026-05-19 15:17:00")

# --- Artikel: Gruppe, Name, Kategorie, Preis 2024 in Cent, MwSt, Beliebtheit, Saison -----------
ARTIKEL = pd.DataFrame([
    ("Benzin", "Super E5", "Kraftstoff", 0, 19, 38, ""),
    ("Benzin", "Super E10", "Kraftstoff", 0, 19, 27, ""),
    ("Benzin", "Diesel", "Kraftstoff", 0, 19, 30, ""),
    ("Benzin", "Super Plus", "Kraftstoff", 0, 19, 5, ""),
    ("AdBlue", "AdBlue", "Kraftstoff", 0, 19, 1, ""),
    ("Wäsche", "Autowäsche Basis", "Autowäsche", 899, 19, 45, ""),
    ("Wäsche", "Autowäsche Komfort", "Autowäsche", 1199, 19, 35, ""),
    ("Wäsche", "Autowäsche Premium", "Autowäsche", 1599, 19, 20, ""),
    ("Kaffee", "Kaffee klein", "Bistro", 219, 19, 40, ""),
    ("Kaffee", "Kaffee groß", "Bistro", 289, 19, 35, ""),
    ("Kaffee", "Cappuccino", "Bistro", 299, 19, 25, ""),
    ("Backware", "Brötchen Käse", "Bistro", 319, 7, 28, ""),
    ("Backware", "Brötchen Salami", "Bistro", 339, 7, 27, ""),
    ("Backware", "Croissant", "Bistro", 179, 7, 22, ""),
    ("Backware", "Laugenbrezel", "Bistro", 149, 7, 13, ""),
    ("Backware", "Bockwurst im Brötchen", "Bistro", 349, 7, 10, ""),
    ("Getränk", "Mineralwasser 0,5 l", "Shop-Getränke", 149, 19, 20, "sommer"),
    ("Getränk", "Mineralwasser 1,5 l", "Shop-Getränke", 199, 19, 9, "sommer"),
    ("Getränk", "Cola 0,5 l", "Shop-Getränke", 199, 19, 18, "sommer"),
    ("Getränk", "Cola zuckerfrei 0,5 l", "Shop-Getränke", 199, 19, 12, "sommer"),
    ("Getränk", "Eistee 0,5 l", "Shop-Getränke", 189, 19, 9, "sommer"),
    ("Getränk", "Apfelschorle 0,5 l", "Shop-Getränke", 189, 19, 9, "sommer"),
    ("Getränk", "Energydrink 0,25 l", "Shop-Getränke", 179, 19, 17, ""),
    ("Getränk", "Orangensaft 0,3 l", "Shop-Getränke", 229, 19, 4, ""),
    ("Getränk", "Bier 0,5 l", "Shop-Getränke", 169, 19, 12, ""),
    ("Snack", "Schokoriegel", "Snacks", 129, 7, 30, ""),
    ("Snack", "Kaugummi", "Snacks", 119, 7, 20, ""),
    ("Snack", "Kartoffelchips", "Snacks", 279, 7, 14, ""),
    ("Snack", "Fruchtgummi", "Snacks", 189, 7, 14, ""),
    ("Snack", "Müsliriegel", "Snacks", 149, 7, 10, ""),
    ("Snack", "Nussmischung", "Snacks", 299, 7, 8, ""),
    ("Snack", "Eis am Stiel", "Snacks", 219, 7, 9, "eis"),
    ("Snack", "Eiswaffel", "Snacks", 249, 7, 6, "eis"),
    ("Tabak", "Zigaretten 20 Stück", "Tabak", 819, 19, 48, ""),
    ("Tabak", "Zigaretten 27 Stück", "Tabak", 1099, 19, 22, ""),
    ("Tabak", "Drehtabak 30 g", "Tabak", 729, 19, 14, ""),
    ("Tabak", "E-Zigarette", "Tabak", 899, 19, 7, ""),
    ("Tabak", "Feuerzeug", "Tabak", 159, 19, 9, ""),
    ("Zubehör", "Scheibenfrostschutz 3 l", "Autozubehör", 899, 19, 30, "winter"),
    ("Zubehör", "Eiskratzer", "Autozubehör", 399, 19, 15, "winter"),
    ("Zubehör", "Scheibenreiniger 2 l", "Autozubehör", 549, 19, 10, "sommer"),
    ("Zubehör", "Motoröl 1 l", "Autozubehör", 1799, 19, 9, ""),
    ("Zubehör", "Lufterfrischer", "Autozubehör", 299, 19, 12, ""),
    ("Zubehör", "Warnweste", "Autozubehör", 599, 19, 3, ""),
    ("Zeitschrift", "Tageszeitung", "Zeitschriften", 229, 7, 60, ""),
    ("Zeitschrift", "Illustrierte", "Zeitschriften", 389, 7, 22, ""),
    ("Zeitschrift", "Autozeitschrift", "Zeitschriften", 499, 7, 18, ""),
], columns=["gruppe", "artikel", "kategorie", "preis", "mwst", "beliebt", "saison"])
GRUPPEN = list(ARTIKEL.gruppe.unique())
ist_sprit = (ARTIKEL.kategorie == "Kraftstoff").to_numpy()
# Ladenpreise steigen jährlich um 3 % und enden immer auf 9 Cent
ladenpreis = np.stack([np.round(ARTIKEL.preis * 1.03**j / 10).astype(int) * 10 - 1 for j in range(3)], axis=1)


def ar1(n, phi, sigma):
    """Zufallsreihe mit Gedächtnis (heute hängt von gestern ab)."""
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + rng.normal(0, sigma)
    return x


# --- Tageswerte: Wetter, Spritpreise, Belegzahlen ---------------------------------------------
doy = tage.dayofyear.to_numpy()
temperatur = 11 - 9.5 * np.cos(2 * np.pi * (doy - 20) / 365.25) + ar1(D, 0.8, 2)
sommer = np.exp(0.05 * (temperatur - 11))
winter = 1 / (1 + np.exp((temperatur - 4) / 1.5))
fruehjahr = 1 + 0.9 * np.exp(-((doy - 95) / 28) ** 2)

stunden_offset = np.array([1, 1, 1, 2, 3, 5, 7, 7, 6, 4, 3, 2, 2, 1, 0, -1, -2, -3, -5, -6, -6, -4, -1, 0]) / 100
super_tag = 1.76 + ar1(D, 0.99, 0.010)
diesel_tag = 1.64 + 0.6 * (super_tag - 1.76) + ar1(D, 0.98, 0.007)
basis = np.stack([super_tag, super_tag - 0.06, diesel_tag, super_tag + 0.12])
sprit = basis[:, :, None] + stunden_offset + rng.normal(0, 0.006, (4, D, 24))
sprit = np.floor(sprit * 100).astype(int) * 10 + 9  # Zehntelcent, endet immer auf 9
adblue = np.array([899, 929, 959])

schnitt30 = pd.Series(super_tag).rolling(30, min_periods=1).mean().to_numpy()
preiseffekt = np.exp(-4 * (sprit[0] / 1000 / schnitt30[:, None] - 1))

PROFIL_WERKTAG = np.array([8, 5, 4, 5, 10, 28, 58, 70, 60, 46, 42, 42, 44, 44, 46, 54, 66, 68, 58, 44, 32, 24, 17, 12])
PROFIL_WE = np.array([16, 12, 9, 7, 7, 10, 18, 28, 42, 54, 60, 60, 56, 52, 50, 50, 52, 52, 46, 38, 30, 25, 21, 18])
wtag = tage.dayofweek.to_numpy()
profil = np.where(wtag[:, None] >= 5, PROFIL_WE / PROFIL_WE.sum(), PROFIL_WERKTAG / PROFIL_WERKTAG.sum())
tagfaktor = np.array([1.02, 0.97, 0.98, 1.02, 1.14, 1.06, 0.82])[wtag] * np.exp(rng.normal(0, 0.05, D))
ruhig = {(12, 24): 0.5, (12, 25): 0.35, (1, 1): 0.4}
tagfaktor *= [ruhig.get((t.month, t.day), 1) for t in tage]
jahre = np.arange(D) / 365.25
tank_h = rng.poisson((395 * tagfaktor * 0.995**jahre)[:, None] * profil * preiseffekt)
shop_h = rng.poisson((315 * tagfaktor * 1.06**jahre)[:, None] * profil)

# --- Belege ------------------------------------------------------------------------------------
slots = np.arange(D * 24)
b_slot = np.concatenate([np.repeat(slots, tank_h.ravel()), np.repeat(slots, shop_h.ravel())])
tankt = np.arange(len(b_slot)) < tank_h.sum()
b_zeit = b_slot * 3600 + rng.integers(0, 3600, len(b_slot))
offen = (b_zeit < AUSFALL[0]) | (b_zeit >= AUSFALL[1])
b_zeit, tankt = b_zeit[offen], tankt[offen]
folge = np.argsort(b_zeit, kind="stable")
b_zeit, tankt = b_zeit[folge], tankt[folge]
n = len(b_zeit)
b_tag, b_std = b_zeit // DAY, b_zeit % DAY // 3600
fortschritt = b_tag / D


def kassierer(zeit, kasse):
    """8-Tage-Schichtplan: Früh K1, Früh K2, Spät K1, Spät K2, Nacht, 3x frei. Schichtwechsel 6/14/22 Uhr."""
    schichttag, std = (zeit - 6 * 3600) // DAY, zeit % DAY // 3600
    platz = np.where((std >= 6) & (std < 14), kasse - 1, np.where((std >= 14) & (std < 22), kasse + 1, 4))
    return (platz - schichttag) % 8 + 1


b_kasse = np.where((b_std >= 6) & (b_std < 22) & (rng.random(n) < 0.42), 2, 1)
b_kassierer = kassierer(b_zeit, b_kasse)

# Bonuskunden: nummeriert nach Beitritt, Hälfte schon vor 2024 dabei, ein Viertel wandert ab
NK = 6000
beitritt = np.sort(np.where(np.arange(NK) < NK // 2, 0, rng.integers(1, D - 20, NK)))
austritt = np.where(rng.random(NK) < 0.25, beitritt + 60 + rng.random(NK) * (D - beitritt), 2 * D)
austritt[KARTEN_KUNDE] = 2 * D
gewicht = rng.pareto(1.2, NK) + 0.05
gewicht = gewicht / (1 + gewicht / (6 * gewicht.mean()))  # auch Stammkunden kommen höchstens etwa alle zwei Tage
gewicht[KARTEN_KUNDE] = gewicht.mean()
b_kunde = np.full(n, -1)
hat_karte = rng.random(n) < 0.27 + 0.14 * fortschritt
grenzen = np.searchsorted(b_tag, np.arange(D + 1))
for d in range(D):
    ziel = np.flatnonzero(hat_karte[grenzen[d]:grenzen[d + 1]]) + grenzen[d]
    g = gewicht * ((beitritt <= d) & (austritt > d))
    b_kunde[ziel] = rng.choice(NK, len(ziel), p=g / g.sum())
stammsorte = rng.choice(4, NK, p=[0.38, 0.27, 0.30, 0.05])
b_sorte = rng.choice(4, n, p=[0.38, 0.27, 0.30, 0.05])
b_sorte = np.where((b_kunde >= 0) & (rng.random(n) < 0.93), stammsorte[b_kunde], b_sorte)
missbrauch = (b_kunde < 0) & (b_kassierer == KARTEN_KASSIERER) & (b_tag >= KARTEN_AB) & (rng.random(n) < 0.07)
b_kunde[missbrauch] = KARTEN_KUNDE

# Zahlungsart: Bar sinkt, Mobile steigt, Tankkarte nur beim Tanken
ZAHLUNG = np.array(["Bar", "Girocard", "Kreditkarte", "Tankkarte", "Mobile Payment"])
bar = (0.38 - 0.11 * fortschritt) * np.where(tankt, 0.8, 1.3)
mobil = 0.06 + 0.13 * fortschritt
karten = np.stack([bar, 1 - bar - mobil - 0.12 - 0.09 * tankt, np.full(n, 0.12), 0.09 * tankt, mobil], axis=1)
b_zahlung = (rng.random(n)[:, None] > karten.cumsum(axis=1)).sum(axis=1).clip(max=4)

# --- Warenkörbe: ein Hauptgrund je Beleg, weitere Gruppen kommen mit Wahrscheinlichkeit dazu ---
MITNAHME = pd.DataFrame({  # Zeile = Hauptgrund, Spalte = Zusatzkauf
    "Benzin": [0, 0, .080, .130, .035, .150, .130, .085, .035, .035],
    "Wäsche": [0, 0, 0, .160, .040, .120, .080, .050, .060, .020],
    "Kaffee": [0, 0, .004, 0, .420, .080, .150, .110, .003, .090],
    "Backware": [0, 0, .004, .450, 0, .260, .100, .060, .003, .060],
    "Getränk": [0, 0, .003, .040, .100, 0, .330, .130, .004, .030],
    "Snack": [0, 0, .003, .100, .060, .380, 0, .080, .003, .040],
    "Tabak": [0, 0, .003, .150, .050, .200, .130, 0, .003, .050],
    "Zubehör": [0, 0, .060, .080, .030, .100, .080, .050, 0, .020],
    "Zeitschrift": [0, 0, .004, .300, .150, .100, .100, .120, .003, 0],
}, index=GRUPPEN).T.reindex(GRUPPEN, fill_value=0).to_numpy()
morgens = np.array([.6, .5, .5, .8, 1.3, 1.8, 2, 2, 1.8, 1.5, 1.2, 1, .9, .9, 1, 1, .8, .7, .6, .5, .5, .5, .5, .5])[b_std]
waschbetrieb = (b_std >= 7) & (b_std < 21)
so, wi, wasch = sommer[b_tag], winter[b_tag], fruehjahr[b_tag] * waschbetrieb
einfluss = np.stack([np.ones(n), np.ones(n), wasch, morgens, morgens, so, 0.85 + 0.15 * so**2,
                     np.ones(n), 0.5 + 2.2 * wi, np.where(b_std < 12, 1.4, 0.6)], axis=1)
haupt_p = np.array([0, 0, .025, .22, .11, .19, .10, .23, .025, .075]) * einfluss
haupt_p = haupt_p.cumsum(axis=1) / haupt_p.sum(axis=1, keepdims=True)
haupt = np.where(tankt, 0, (rng.random(n)[:, None] > haupt_p).sum(axis=1).clip(max=9))
korb = rng.random((n, 10)) < MITNAHME[haupt] * einfluss
korb[np.arange(n), haupt] = True
korb[:, 1] = tankt & (b_sorte == 2) & (rng.random(n) < 0.04)  # AdBlue nur zu Diesel

# --- Positionen je Gruppe ----------------------------------------------------------------------
teile = []
for g, gruppe in enumerate(GRUPPEN):
    r = np.flatnonzero(korb[:, g])
    t, j = b_tag[r], tage.year.to_numpy()[b_tag[r]] - 2024
    if gruppe == "Benzin":
        art = b_sorte[r]
        menge = (rng.normal(np.where(art == 2, 43, 36), 13).clip(5, 85) * 100).astype(int)
        preis = sprit[art, t, b_std[r]]
    elif gruppe == "AdBlue":
        art = np.full(len(r), 4)
        menge, preis = rng.integers(500, 2000, len(r)), adblue[j]
    else:
        idx = np.flatnonzero(ARTIKEL.gruppe == gruppe)
        saison = {"": np.ones(D), "sommer": sommer, "eis": sommer**2.5, "winter": 0.05 + 2 * winter}
        p = np.stack([ARTIKEL.beliebt[i] * saison[ARTIKEL.saison[i]][t] for i in idx], axis=1)
        p = p.cumsum(axis=1) / p.sum(axis=1, keepdims=True)
        art = idx[(rng.random(len(r))[:, None] > p).sum(axis=1).clip(max=len(idx) - 1)]
        mehr = 0 if gruppe in ("Wäsche", "Zeitschrift") else 0.14
        menge = (1 + (rng.random(len(r)) < mehr) + (rng.random(len(r)) < mehr / 4)) * 100
        preis = ladenpreis[art, j] * 10
    menge = menge + (menge * preis % 1000 == 500)  # keine Halbcent-Grenzfälle, damit round() überall gleich rundet
    teile.append(pd.DataFrame({"b": r, "art": art, "menge": menge, "preis": preis}))
pos = pd.concat(teile).sort_values("b", kind="stable", ignore_index=True)

b, art = pos.b.to_numpy(), pos.art.to_numpy()
kategorie = ARTIKEL.kategorie.to_numpy()[art]
pos["zeit"], pos["kasse"], pos["zahlung"], pos["kunde"] = b_zeit[b], b_kasse[b], b_zahlung[b], b_kunde[b]
brutto = (pos.menge * pos.preis + 500) // 1000
pos["rabatt"] = np.where((pos.kunde >= 0) & (kategorie == "Autowäsche"), (brutto + 5) // 10, 0)
pos["betrag"] = brutto - pos.rabatt
punkte = np.where(ist_sprit[art], pos.menge // 100, np.where(kategorie == "Tabak", 0, pos.betrag // 100 * 2))
pos["punkte"] = np.where(pos.kunde >= 0, punkte, 0)
pos["vorgang"] = "Verkauf"

# --- Stornos: je betroffenem Beleg wird eine zufällige Position gespiegelt ---------------------
nachts = (b_std >= 22) | (b_std < 6)
verdacht = (b_kassierer == STORNO_KASSIERER) & (b_zeit >= STORNO_AB * DAY) & (b_zahlung == 0)
storno_p = np.where(verdacht, np.where(nachts, 0.25, 0.02), 0.008)
sb = np.flatnonzero(rng.random(n) < storno_p)
erste, anzahl = np.searchsorted(b, sb), np.bincount(b, minlength=n)[sb]
storno = pos.iloc[erste + rng.integers(0, anzahl)].copy()
storno[["menge", "rabatt", "betrag", "punkte"]] *= -1
storno["vorgang"] = "Storno"
storno["zeit"] += rng.integers(60, 720, len(storno))
storno["b"] = n + np.arange(len(storno))
storno_std = storno.zeit % DAY // 3600
storno.loc[(storno_std >= 22) | (storno_std < 6), "kasse"] = 1  # Kasse 2 ist nachts zu
storno = storno[(storno.zeit < D * DAY) & ((storno.zeit < AUSFALL[0]) | (storno.zeit >= AUSFALL[1]))]


# --- Kassenbewegungen --------------------------------------------------------------------------
def bewegung(vorgang, zeit, betrag, b_start):
    return pd.DataFrame({"b": b_start + np.arange(len(zeit)), "zeit": zeit, "kasse": 1, "zahlung": 0, "kunde": -1,
                         "rabatt": 0, "betrag": betrag, "punkte": 0, "vorgang": vorgang})


bank_zeit = np.arange(D) * DAY + rng.integers(23 * 3600, 23 * 3600 + 50 * 60, D)
diff_tag = np.flatnonzero(rng.random(D) < 0.22)
diff_betrag = np.round(rng.normal(0, 700, len(diff_tag))).astype(int).clip(-2500, 2500)
diff_betrag[diff_betrag == 0] = -100
differenz = bewegung("Kassendifferenz", bank_zeit[diff_tag] - rng.integers(60, 300, len(diff_tag)), diff_betrag, 2 * n)
fluss = pd.concat([pos, storno, differenz])
fluss = fluss[fluss.zahlung == 0].sort_values("zeit")
kum = np.append(0, fluss.betrag.cumsum())[np.searchsorted(fluss.zeit, bank_zeit, side="right")]
# Nach der Einzahlung bleiben rund 500 bis 900 Euro Wechselgeld in der Kasse
abgefuehrt = (kum - rng.integers(0, 40000, D)) // 5000 * 5000
bank = bewegung("Bankeinzahlung", bank_zeit, -np.diff(abgefuehrt, prepend=0), 3 * n)
anfang = bewegung("Anfangsbestand", np.array([0]), 50000, -1)

# --- Zusammenführen und formatieren ------------------------------------------------------------
alle = pd.concat([anfang, pos, storno, differenz, bank]).sort_values(["zeit", "b"], kind="stable", ignore_index=True)
ware = alle.art.notna().to_numpy()
a = alle.art.fillna(0).astype(int).to_numpy()
euro = "{:.2f}".format
df = pd.DataFrame({
    "buchungs_id": np.arange(1, len(alle) + 1),
    "beleg_nr": 100000 + (alle.b != alle.b.shift()).cumsum(),
    "zeitstempel": (START + pd.to_timedelta(alle.zeit, unit="s")).dt.strftime("%Y-%m-%d %H:%M:%S"),
    "kasse": alle.kasse,
    "kassierer_id": np.array([f"M{i:02d}" for i in range(9)])[kassierer(alle.zeit.to_numpy(), alle.kasse.to_numpy())],
    "vorgang": alle.vorgang,
    "artikel": np.where(ware, ARTIKEL.artikel.to_numpy()[a], ""),
    "kategorie": np.where(ware, ARTIKEL.kategorie.to_numpy()[a], ""),
    "menge": (alle.menge / 100).map(euro, na_action="ignore"),
    "einheit": np.where(ware, np.where(ist_sprit[a], "Liter", "Stück"), ""),
    "einzelpreis": (alle.preis / 1000).map("{:.3f}".format, na_action="ignore"),
    "rabatt": (alle.rabatt / 100).map(euro),
    "betrag": (alle.betrag / 100).map(euro),
    "mwst_satz": np.where(ware, ARTIKEL.mwst.to_numpy()[a].astype(str), ""),
    "zahlungsart": ZAHLUNG[alle.zahlung],
    "kundennummer": np.where(alle.kunde >= 0, "K" + (100001 + alle.kunde).astype(str), ""),
    "bonuspunkte": alle.punkte,
})

# --- Datenfehler -------------------------------------------------------------------------------
verkauf = df.vorgang == "Verkauf"
schief = np.flatnonzero(verkauf & (rng.random(len(df)) < 0.003))
kat = df.kategorie.to_numpy(dtype=object, copy=True)
kat[schief] = [(k.upper(), " " + k, k + " ")[v] for k, v in zip(kat[schief], rng.integers(0, 3, len(schief)))]
df["kategorie"] = kat
unbar = verkauf & (df.zahlungsart != "Bar")
df.loc[unbar & (rng.random(len(df)) < 0.002 * verkauf.sum() / unbar.sum()), "zahlungsart"] = ""
kopien = np.ones(len(df), dtype=int)
kopien[rng.choice(np.flatnonzero(verkauf), 1500, replace=False)] = 2
n_sauber = len(df)
df.iloc[np.repeat(np.arange(len(df)), kopien)].to_csv(OUT, sep=";", index=False, encoding="utf-8")

# --- Selbsttest auf der wieder eingelesenen Datei ----------------------------------------------
c = pd.read_csv(OUT, sep=";", parse_dates=["zeitstempel"])
assert 1_200_000 <= len(c) <= 1_600_000 and os.path.getsize(OUT) < 170e6
assert c.zeitstempel.is_monotonic_increasing
assert c.duplicated().sum() == 1500 and (c.duplicated() == c.buchungs_id.duplicated()).all()
u = c.drop_duplicates()
assert len(u) == n_sauber and (u.buchungs_id.diff().dropna() == 1).all()
w = u[u.vorgang.isin(["Verkauf", "Storno"])]
k = u[~u.vorgang.isin(["Verkauf", "Storno"])]
assert ((w.menge * w.einzelpreis).round(2) - w.rabatt - w.betrag).abs().max() < 1e-6
assert (w.betrag[w.vorgang == "Verkauf"] > 0).all() and (w.betrag[w.vorgang == "Storno"] < 0).all()
bestand = (u.betrag[u.zahlungsart == "Bar"] * 100).round().astype(int).cumsum()
assert bestand.min() >= 0
kat_ok = w.kategorie.str.strip().str.lower()
betr = (w.betrag.abs() * 100).round().astype(int)
soll = np.where(kat_ok == "kraftstoff", w.menge.abs() // 1, np.where(kat_ok == "tabak", 0, betr // 100 * 2))
assert (w.bonuspunkte == np.where(w.kundennummer.isna(), 0, soll * np.sign(w.betrag))).all()
wasch10 = (w.rabatt != 0) == (w.kundennummer.notna() & (kat_ok == "autowäsche"))
assert wasch10.all() and ((w.rabatt - (w.menge * w.einzelpreis * 0.1).round(2)).abs()[w.rabatt != 0] < 1e-6).all()
je_beleg = u.groupby("beleg_nr")
assert (je_beleg[["zeitstempel", "kasse", "kassierer_id", "vorgang"]].nunique() == 1).all().all()
assert (je_beleg[["zahlungsart", "kundennummer"]].nunique() <= 1).all().all()
mit_karte = w.kundennummer.notna().groupby(w.beleg_nr)
assert (mit_karte.min() == mit_karte.max()).all()
assert not w.drop(columns=["zahlungsart", "kundennummer"]).isna().any().any()
assert not w[w.vorgang == "Storno"].zahlungsart.isna().any()
leer = ["artikel", "kategorie", "menge", "einheit", "einzelpreis", "mwst_satz", "kundennummer"]
assert k[leer].isna().all().all() and (k.zahlungsart == "Bar").all() and not k.drop(columns=leer).isna().any().any()
assert (k.vorgang == "Anfangsbestand").sum() == 1 and u.vorgang.iloc[0] == "Anfangsbestand" and (k.vorgang == "Bankeinzahlung").sum() == D
erst = w.dropna(subset="kundennummer").groupby("kundennummer").zeitstempel.min()
assert (erst >= START + pd.to_timedelta(beitritt[erst.index.str[1:].astype(int) - 100001], unit="D")).all()
print(f"OK: {len(c):,} Zeilen, {os.path.getsize(OUT) / 1e6:.1f} MB, Kunde (b) K{100001 + KARTEN_KUNDE}, Endbestand {bestand.iloc[-1] / 100:.2f}")
