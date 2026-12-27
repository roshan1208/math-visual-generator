"""benford reel: snapshot the real numbers once (World Bank WDI, year 2023) into data/wdi_2023_money.json, so the reel,
verify.py and the caption all read the same frozen values. Re-running overwrites the snapshot (the fetch date is stored).
Run: python fetch_data.py"""
import datetime
import json
import urllib.request
from pathlib import Path

OUT = Path(__file__).parent / "data" / "wdi_2023_money.json"
API = "https://api.worldbank.org/v2"
YEAR = "2023"
# money indicators in current US$ (the same 15 used in the plan, REELS_PLANS #22 v2)
MONEY = {
    "NY.GDP.MKTP.CD": "GDP",
    "NY.GNP.MKTP.CD": "GNI",
    "NE.EXP.GNFS.CD": "exports",
    "NE.IMP.GNFS.CD": "imports",
    "NE.CON.GOVT.CD": "government spending",
    "NE.CON.PRVT.CD": "household spending",
    "NE.GDI.TOTL.CD": "investment",
    "FI.RES.TOTL.CD": "reserves",
    "BX.TRF.PWKR.CD.DT": "remittances received",
    "BX.KLT.DINV.CD.WD": "foreign direct investment",
    "NV.AGR.TOTL.CD": "farming output",
    "NV.IND.TOTL.CD": "industry output",
    "NV.SRV.TOTL.CD": "services output",
    "NY.GDP.PCAP.CD": "GDP per person",
    "NY.GNP.PCAP.CD": "GNI per person",
}


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def main():
    meta = get(f"{API}/country?format=json&per_page=400")[1]
    real = {m["iso2Code"]: m["name"] for m in meta if m["region"]["value"] != "Aggregates"}
    rows = []
    for code, name in MONEY.items():
        d = get(f"{API}/country/all/indicator/{code}?date={YEAR}&format=json&per_page=400")[1] or []
        for r in d:
            v = r["value"]
            if r["country"]["id"] in real and v is not None and v > 0:
                rows.append({"iso3": r["countryiso3code"], "country": real[r["country"]["id"]], "indicator": code,
                             "stat": name, "usd": v})
    jpy = get(f"{API}/country/JP/indicator/PA.NUS.FCRF?date={YEAR}&format=json")[1][0]["value"]
    snap = {"source": "World Bank, World Development Indicators (api.worldbank.org/v2), year " + YEAR,
            "fetched": datetime.date.today().isoformat(), "economies": len(real), "indicators": MONEY,
            "jpy_per_usd": jpy, "jpy_source": "World Bank PA.NUS.FCRF, Japan, " + YEAR + " (official rate, period average)",
            "rows": rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, indent=0, ensure_ascii=False), encoding="utf-8")
    print(len(rows), "numbers;", len({r["iso3"] for r in rows}), "economies; JPY", jpy, "->", OUT)


if __name__ == "__main__":
    main()
