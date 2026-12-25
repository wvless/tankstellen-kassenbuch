from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

# Zielgröße: Verkaufsbelege pro Tag
y = belege.groupby(belege["zeitstempel"].dt.normalize()).size()
datum = y.index

# Merkmale. Categorical legt alle 7 bzw. 12 Spalten an, auch wenn ein Wert mal fehlt
wochentag = pd.Categorical(datum.dayofweek, categories=range(7))
monat = pd.Categorical(datum.month, categories=range(1, 13))
X = pd.concat([
    pd.get_dummies(wochentag, prefix="wochentag", dtype=float),
    pd.get_dummies(monat, prefix="monat", dtype=float),
], axis=1).set_index(datum)
X["tag_nr"] = (datum - pd.Timestamp("2024-01-01")).days
X["sondertag"] = datum.strftime("%m-%d").isin(["12-24", "12-25", "01-01"]).astype(int)

# Zeitlich trennen, nicht zufällig: Vorhersagen heißt, die Zukunft nicht zu kennen
X_train, y_train = X.loc[:"2026-05-31"], y.loc[:"2026-05-31"]
X_test, y_test = X.loc["2026-06-01":"2026-11-30"], y.loc["2026-06-01":"2026-11-30"]

vorhersage = {}
mittel = y_train.groupby(y_train.index.dayofweek).mean()
vorhersage["Basis"] = mittel.loc[y_test.index.dayofweek].to_numpy()

linear = LinearRegression().fit(X_train, y_train)
vorhersage["LinearRegression"] = linear.predict(X_test)

wald = RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42)
vorhersage["RandomForest"] = wald.fit(X_train, y_train).predict(X_test)

guete = pd.DataFrame({
    name: {"MAE": (y_test - p).abs().mean(),
           "MAPE": ((y_test - p).abs() / y_test).mean() * 100,
           "Schnitt_Vorhersage": p.mean()}
    for name, p in vorhersage.items()
}).T

print(len(X_train), "Trainingstage,", len(X_test), "Testtage, im Schnitt", round(y_test.mean(), 1), "Belege")
print(guete.round(2))
