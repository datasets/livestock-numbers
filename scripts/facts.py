"""Print the exact values behind the README, chart and promotion claims.    python3 scripts/facts.py"""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
read = lambda p: list(csv.DictReader(open(R / p, encoding="utf-8")))
W = {int(r["year"]): {k: int(v or 0) for k, v in r.items()} for r in read("data/world.csv")}
L = read("data/livestock.csv")
H = {(r["country"], r["species"], int(r["year"])): int(r["head"]) for r in L}
last, animals = max(W), [k for k in W[1961] if k not in ("year", "people")]
for y in (1961, last):
    w = W[y]; total = sum(w[a] for a in animals); four = sum(w[a] for a in ("cattle", "sheep", "goats", "pigs"))
    print(y, f"people {w['people']:,}; chickens {w['chickens']:,} = {w['chickens']/w['people']:.2f} per person, {100*w['chickens']/total:.1f}% of all animals;",
          f"cattle {w['cattle']:,} = 1 per {w['people']/w['cattle']:.2f} people; cattle+sheep+goats+pigs {four:,} = {four/w['people']:.2f} per person")
print("times 1961:", {a: round(W[last][a] / W[1961][a], 2) for a in animals if W[1961][a]}, "people", round(W[last]["people"] / W[1961]["people"], 2))
print("horses", W[last]["horses"], "donkeys", W[last]["donkeys"])
for r in read("data/top-keepers.csv"):
    if int(r["year"]) == last: print("most", r["species"], r["country"], r["head"], r["share_of_world"] + "%")
A = {y: v for (c, s, y), v in H.items() if (c, s) == ("Australia", "Sheep")}
print("Australia sheep: peak", max((v, y) for y, v in A.items()), "last", A[last])
now = [r for r in L if int(r["year"]) == last]
print(f"official share of {last} rows: {100*sum(r['basis'] == 'official' for r in now)/len(now):.1f}%")
print("mainland China official poultry years:", sorted({(r["species"], r["year"]) for r in L if r["country"] == "China, mainland" and r["species"] in ("Geese", "Ducks", "Chickens") and r["basis"] == "official"}))
print("Indonesia chickens 2016, 2017:", H["Indonesia", "Chickens", 2016], H["Indonesia", "Chickens", 2017], "world rise", W[2017]["chickens"] - W[2016]["chickens"])
U = "United States of America"; print("US turkeys 1990, 1991:", H[U, "Turkeys", 1990], H[U, "Turkeys", 1991])
for s, k in (("Chickens", "chickens"), ("Turkeys", "turkeys")):
    print(f"{s} {last}: world above sum of countries by {100*(1-sum(v for (c, sp, y), v in H.items() if sp == s and y == last)/W[last][k]):.1f}%")
print("mainland China pigs:", {y: H["China, mainland", "Pigs", y] for y in (2018, 2019, 2021, last)})
s = next(r for r in read("archive/livestock-stocks.csv") if r["Element"].startswith("Producing"))
print(f"chickens slaughtered for meat {last}: {float(s[f'Y{last}'])*1000:,.0f} = {float(s[f'Y{last}'])*1000/W[last]['chickens']:.2f} x chickens alive")
