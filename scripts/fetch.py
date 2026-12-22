"""Download FAO's livestock numbers and world population into archive/.
    python3 scripts/fetch.py        (standard library only)

The FAOSTAT crops and livestock zip is about 25 MB, so it isn't kept. archive/ holds the rows we use,
unchanged: livestock-stocks.csv (element "Stocks", every area, plus the world row for chickens
slaughtered for meat), world-population.csv (the world row of FAOSTAT's population table), and
sources.json with the URL, size, sha256 and release date of each zip.
"""
import csv, datetime, hashlib, io, json, pathlib, time, urllib.request, zipfile

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
BASE = "https://bulks-faostat.fao.org/production/"


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


def livestock(r):
    if r["Element"] == "Stocks":
        return True
    return (r["Area"], r["Item"], r["Element"]) == (
        "World", "Meat of chickens, fresh or chilled", "Producing Animals/Slaughtered")


def population(r):
    return r["Area"] == "World" and r["Element"] == "Total Population - Both sexes"


catalogue = json.loads(get(BASE + "datasets_E.json").decode("latin-1"))["Datasets"]["Dataset"]
released = {d["DatasetCode"]: d["DateUpdate"][:10] for d in catalogue}

files = []
for code, stem, keep, out in [("QCL", "Production_Crops_Livestock_E_All_Data", livestock, "livestock-stocks.csv"),
                              ("OA", "Population_E_All_Data", population, "world-population.csv")]:
    url = f"{BASE}{stem}.zip"
    body = get(url)
    n = 0
    with zipfile.ZipFile(io.BytesIO(body)) as z, z.open(f"{stem}.csv") as raw, \
            open(ARCHIVE / out, "w", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
        w = csv.DictWriter(f, reader.fieldnames, lineterminator="\n")
        w.writeheader()
        for r in reader:
            if keep(r):
                w.writerow(r)
                n += 1
    if not n:
        raise SystemExit(f"fetch: no rows kept from {url}: element or area names changed")
    files.append({"name": out, "url": url, "zipBytes": len(body), "zipSha256": hashlib.sha256(body).hexdigest(),
                  "released": released.get(code), "rowsKept": n,
                  "note": "filtered extract, rows unchanged; the zip itself is not kept"})
    print(f"{url}: {len(body)} bytes, {n} rows kept, released {released.get(code)}")
(ARCHIVE / "sources.json").write_text(json.dumps(
    {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}, indent=2) + "\n")
