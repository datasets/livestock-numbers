"""Build data/*.csv from archive/ (FAOSTAT livestock numbers and world population).
    python3 scripts/build.py        (standard library only)

livestock.csv: one row per country, species and year. regions.csv: FAO's own totals for the world,
continents, sub-regions, groupings and all of China, kept apart so nothing is counted twice.
world.csv: one row per year, a column per species, with the number of people.
top-keepers.csv: the country with the most of each species, every year.

Poultry and rabbits are published in thousands and are multiplied out here. FAO's combined items
(cattle and buffaloes, sheep and goats, poultry birds) and beehives are left out. Stops if the columns,
species, areas or units change, a year is missing, a key repeats, or the parts don't match FAO's totals.
"""
import csv, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
# FAO item code: (name here, FAO's name, thousands?)
SPECIES = {
    "866": ("Cattle", "Cattle", False), "946": ("Buffaloes", "Buffalo", False),
    "976": ("Sheep", "Sheep", False), "1016": ("Goats", "Goats", False),
    "1034": ("Pigs", "Swine / pigs", False), "1096": ("Horses", "Horses", False),
    "1107": ("Donkeys", "Asses", False), "1110": ("Mules and hinnies", "Mules and hinnies", False),
    "1126": ("Camels", "Camels", False), "1157": ("Llamas and alpacas", "Other camelids", False),
    "1057": ("Chickens", "Chickens", True), "1068": ("Ducks", "Ducks", True),
    "1072": ("Geese", "Geese", True), "1079": ("Turkeys", "Turkeys", True),
    "1083": ("Other birds", "Other birds", True), "1140": ("Rabbits and hares", "Rabbits and hares", True),
    "1150": ("Other rodents", "Other rodents", True)}
SKIP = {"1746": "Cattle and Buffaloes", "2029": "Poultry Birds", "1749": "Sheep and Goats", "1181": "Bees"}
GROUPS = {"1746": ("866", "946"), "1749": ("976", "1016"), "2029": ("1057", "1068", "1072", "1079", "1083")}
ORDER = [v[0] for v in SPECIES.values()]
CHINA, CHINA_PARTS = 351, (41, 96, 128, 214)
CONTINENTS = {5100: "Africa", 5200: "Americas", 5300: "Asia", 5400: "Europe", 5500: "Oceania"}
GROUPINGS = {5707, 5801, 5802, 5803, 5815, 5817}
# areas that split or merged: these must never have a figure in the same year as their successors
SPLITS = {228: (185, 230, 57, 63, 119, 126, 146, 1, 52, 73, 108, 113, 208, 213, 235), 51: (167, 199),
          248: (80, 98, 154, 198, 186, 272, 273), 186: (272, 273), 206: (276, 277), 62: (178, 238), 15: (255, 256)}
BASIS = {"A": "official", "E": "estimate", "I": "imputed", "X": "external"}


def stop(msg):
    raise SystemExit(f"build: {msg}")


def read(name):
    with open(ROOT / "archive" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, header, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"data/{name}: {len(rows)} rows")


rows = read("livestock-stocks.csv")
want = ["Area Code", "Area Code (M49)", "Area", "Item Code", "Item Code (CPC)", "Item", "Element Code", "Element", "Unit"]
cols = list(rows[0])
if cols[:9] != want:
    stop(f"columns changed: {cols[:9]}")
YEARS = [int(c[1:]) for c in cols if re.fullmatch(r"Y\d{4}", c)]
if YEARS != list(range(1961, YEARS[-1] + 1)) or YEARS[-1] < 2024:
    stop(f"years not continuous from 1961: {YEARS[0]} to {YEARS[-1]}")

head, basis, name, m49, raw = {}, {}, {}, {}, {}
for r in rows:
    if r["Element"] != "Stocks":
        continue
    code, area = r["Item Code"], int(r["Area Code"])
    known = SPECIES[code][1] if code in SPECIES else SKIP.get(code)
    if known != r["Item"]:
        stop(f"unknown or renamed item {code} {r['Item']!r}")
    unit = "No" if code == "1181" else "1000 An" if code == "2029" or (code in SPECIES and SPECIES[code][2]) else "An"
    if r["Unit"] != unit:
        stop(f"{r['Item']}: unit {r['Unit']!r}, expected {unit!r}")
    name[area], m49[area] = r["Area"], r["Area Code (M49)"].lstrip("'")
    for y in YEARS:
        v, flag = r[f"Y{y}"], r[f"Y{y}F"]
        if v == "":
            if flag not in ("", "M"):
                stop(f"{r['Area']} {r['Item']} {y}: flag {flag} but no value")
            continue
        n = float(v)
        if n < 0 or n != int(n):
            stop(f"{r['Area']} {r['Item']} {y}: {v} is not a whole number of animals")
        k = (area, code, y)
        if k in raw:
            stop(f"repeated row {k}")
        raw[k] = int(n) * (1000 if unit == "1000 An" else 1)
        if code in SPECIES:
            head[k] = raw[k]
            b = "unofficial" if flag == "X" and r[f"Y{y}N"] == "Unofficial figure" else BASIS.get(flag)
            if not b:
                stop(f"{r['Area']} {r['Item']} {y}: unknown flag {flag!r}")
            basis[k] = b

aggregates = {a for a in name if a >= 5000}
countries = sorted((a for a in name if a < 5000 and a != CHINA), key=lambda a: name[a])
if {a: name.get(a) for a in CONTINENTS} != CONTINENTS or name.get(5000) != "World" or name.get(CHINA) != "China":
    stop("area codes for the world, continents or China changed")
if len(set(name[a] for a in countries)) != len(countries):
    stop("two countries share a name")

# --- checks: nothing counted twice, parts match FAO's totals
for old, new in SPLITS.items():
    for a in (old, *new):
        if a not in name:
            stop(f"area {a} is gone")
    for code in SPECIES:
        for y in YEARS:
            if head.get((old, code, y)) is not None and any((a, code, y) in head for a in new):
                stop(f"{name[old]} overlaps its successors: {SPECIES[code][0]} {y}")
for code in SPECIES:
    slack = 3000 if SPECIES[code][2] else 500  # FAO rounds poultry to thousands and pigs to hundreds
    for y in YEARS:
        world = head.get((5000, code, y))
        parts = sum(head.get((a, code, y), 0) for a in countries)
        if world is None:
            if parts:
                stop(f"no world total for {SPECIES[code][0]} {y}")
            continue
        cont = sum(head.get((a, code, y), 0) for a in CONTINENTS)
        if abs(cont - world) > slack:
            stop(f"{SPECIES[code][0]} {y}: continents add to {cont}, world {world}")
        # FAO's totals include countries whose own figure it doesn't publish, so the world can exceed the parts
        gap = (world - parts) / world
        if parts - world > 6000 or gap > (0.0001 if y < 2015 else 0.2):
            stop(f"{SPECIES[code][0]} {y}: countries add to {parts}, world {world}")
        china = head.get((CHINA, code, y))
        if china is not None and abs(china - sum(head.get((a, code, y), 0) for a in CHINA_PARTS)) > slack:
            stop(f"China {SPECIES[code][0]} {y}: parts don't add up")
for g, members in GROUPS.items():
    for a in name:
        for y in YEARS:
            s = sum(raw.get((a, m, y), 0) for m in members)
            # from 2015 a combined figure can include a species FAO doesn't publish on its own
            if (a, g, y) in raw and a < 5000 and (s - raw[a, g, y] > 5000 or (y < 2015 and raw[a, g, y] - s > 5000)):
                stop(f"{name[a]} {SKIP[g]} {y}: {raw[a, g, y]} but members add to {s}")

# --- write
(ROOT / "data").mkdir(exist_ok=True)
iso3 = {r["m49"]: r["iso3"] for r in read("m49-iso3.csv")}
former = {name[a] for a in SPLITS}
for a in countries:
    if m49[a] not in iso3 and name[a] not in former:
        stop(f"no ISO code for {name[a]} (M49 {m49[a]}): add it to archive/m49-iso3.csv")
write("livestock.csv", ["country", "iso3", "area_code", "species", "year", "head", "basis"],
      [[name[a], iso3.get(m49[a], ""), a, SPECIES[c][0], y, head[a, c, y], basis[a, c, y]]
       for a in countries for c in SPECIES for y in YEARS if (a, c, y) in head])


def kind(a):
    return ("world" if a == 5000 else "continent" if a in CONTINENTS else "China total" if a == CHINA
            else "grouping" if a in GROUPINGS else "sub-region")


regions = [5000, *CONTINENTS, *sorted(aggregates - {5000} - set(CONTINENTS) - GROUPINGS), CHINA, *sorted(GROUPINGS)]
write("regions.csv", ["area", "area_type", "area_code", "species", "year", "head", "basis"],
      [["China, total" if a == CHINA else name[a], kind(a), a, SPECIES[c][0], y, head[a, c, y], basis[a, c, y]]
       for a in regions for c in SPECIES for y in YEARS if (a, c, y) in head])

pop = read("world-population.csv")
if len(pop) != 1 or pop[0]["Unit"] != "1000 No":
    stop("population extract changed")
snake = [n.lower().replace(" ", "_") for n in ORDER]
out = []
for y in YEARS:
    p = pop[0].get(f"Y{y}")
    if not p:
        stop(f"no world population for {y}")
    out.append([y, round(float(p) * 1000), *[head.get((5000, c, y), "") for c in SPECIES]])
write("world.csv", ["year", "people", *snake], out)

top = []
for c in SPECIES:
    for y in YEARS:
        world = head.get((5000, c, y))
        if not world:
            continue
        ranked = sorted(((head[a, c, y], a) for a in countries if (a, c, y) in head), reverse=True)
        if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
            stop(f"tie for most {SPECIES[c][0]} in {y}")
        n, a = ranked[0]
        top.append([SPECIES[c][0], y, name[a], n, f"{100 * n / world:.1f}"])
write("top-keepers.csv", ["species", "year", "country", "head", "share_of_world"], top)
