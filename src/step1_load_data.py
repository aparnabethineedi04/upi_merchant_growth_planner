"""Step 1. Turn 7,573 JSON files of PhonePe Pulse into three tidy tables.

The tables are part of this repository, so the project also runs without the raw files.
To rebuild them: git clone --depth 1 https://github.com/PhonePe/pulse data/raw/pulse
"""

import json
import re

import pandas as pd

from config import DATA, RAW, REFERENCE

TYPES = {"P2P": "person_to_person", "Retail": "business", "Utility": "bills"}
SHORT = {"Ntr": "NTR", "Ysr": "YSR", "Sas": "SAS", "Dr Br": "Dr BR", " And ": " and "}


def tidy(name):
    """uttar-pradesh -> Uttar Pradesh, 'pune district' -> Pune"""
    name = name.replace("-", " ").replace(" district", "")
    name = re.sub(r"\s+", " ", name).strip().title()
    for wrong, right in SHORT.items():
        name = re.sub(rf"\b{wrong}\b" if wrong[0] != " " else wrong, right, name)
    return name


def read(folder, level):
    """Yield place, quarter and content of every file in one folder."""
    base = RAW / folder / "country" / "india"
    files = (base / "state").glob("*/*/*.json") if level == "state" else base.glob("*/*.json")
    for path in sorted(files):
        place = tidy(path.parts[-3]) if level == "state" else "India"
        yield place, f"{path.parts[-2]} Q{path.stem}", json.loads(path.read_text())["data"]


def totals(level):
    """Payments by type, users and merchants of the states or of India."""
    rows = {}
    for place, quarter, data in read("aggregated/transaction", level):
        for item in data["transactionData"] or []:
            count = item["paymentInstruments"][0]["count"]
            rows.setdefault((place, quarter), {})[TYPES[item["name"]]] = count
    for kind in ("user", "merchant"):
        for place, quarter, data in read(f"aggregated/{kind}", level):
            count = data["aggregated"]["registeredCount"]
            rows.setdefault((place, quarter), {})[f"{kind}s"] = count
    table = pd.DataFrame.from_dict(rows, orient="index")
    table.index = pd.MultiIndex.from_tuples(table.index, names=["state", "quarter"])
    table["payments"] = table[list(TYPES.values())].sum(axis=1)
    return table.sort_index().reset_index()


def districts():
    rows = {}
    for state, quarter, data in read("map/transaction/hover", "state"):
        for item in data["hoverDataList"] or []:
            key, metric = (state, tidy(item["name"]), quarter), item["metric"][0]
            rows[key] = {"payments": metric["count"], "amount": round(metric["amount"])}
    for kind in ("user", "merchant"):
        for state, quarter, data in read(f"map/{kind}/hover", "state"):
            for name, value in (data["hoverData"] or {}).items():
                row = rows.setdefault((state, tidy(name), quarter), {})
                row[f"{kind}s"] = value["registeredCount"]
    table = pd.DataFrame.from_dict(rows, orient="index")
    table.index = pd.MultiIndex.from_tuples(table.index, names=["state", "district", "quarter"])
    return table.sort_index().reset_index()


if __name__ == "__main__":
    if not RAW.exists():
        print("No raw files in data/raw/pulse. The tables in data/ are used as they are.")
        raise SystemExit
    zones = pd.read_csv(REFERENCE / "state_zone.csv").set_index("state")["zone"]
    tables = {
        "india_quarter": totals("country"),
        "state_quarter": totals("state"),
        "district_quarter": districts(),
    }
    for name, table in tables.items():
        counts = table.select_dtypes("number").columns
        table[counts] = table[counts].astype("Int64")
        if name != "india_quarter":
            assert table["state"].isin(zones.index).all(), "a state has no zone"
        table.to_csv(DATA / f"{name}.csv", index=False)
        print(f"{name}: {len(table):,} rows, {table['quarter'].min()} to {table['quarter'].max()}")
