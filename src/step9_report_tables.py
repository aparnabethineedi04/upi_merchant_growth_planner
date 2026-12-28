"""Step 9. Write the tables of the Power BI report as a small star schema."""

import pandas as pd

from config import COST_PER_PERSON_MONTH, DATA, LATER, OUTPUTS, POWERBI_DATA, REFERENCE, SIGN_UP
from config import WHY
from panel import NOW, NUMBER, QUARTERS, long

SMALL = "Too small for the list"
JOBS = [SIGN_UP, LATER, WHY, SMALL]
PILOT_LINES = ["5% more merchants", "3% more payments", "1% more payments"]
LISTS = {
    "Most payments per merchant": "Payments per merchant",
    "Most users per merchant": "Users per merchant",
    "Most users": "Most users",
    "Fastest payment growth": "Fastest growth",
}


def dimensions():
    zones = pd.read_csv(REFERENCE / "state_zone.csv").sort_values("state")
    states = zones.reset_index(drop=True).rename_axis("state_id").reset_index()
    quarters = pd.DataFrame({"quarter_id": range(len(QUARTERS)), "quarter": QUARTERS})
    quarters["year"] = quarters["quarter"].str[:4].astype(int)
    periods = pd.PeriodIndex(quarters["quarter"].str.replace(" ", ""), freq="Q")
    quarters["days"] = (periods.end_time - periods.start_time).days + 1

    plan = pd.read_csv(OUTPUTS / "district_plan.csv")
    names = long.drop_duplicates(["state", "district"])[["state", "district"]]
    names = names.sort_values(["state", "district"], ignore_index=True)
    names = names.rename_axis("district_id").reset_index()
    plan = names.merge(plan, on=["state", "district"]).sort_values("place")

    districts = names.merge(plan[["district_id", "what_to_do", "city_area"]], how="left")
    districts.insert(1, "state_id", districts["state"].map(states.set_index("state")["state_id"]))
    districts["district_and_state"] = districts["district"] + ", " + districts["state"]
    districts["what_to_do"] = districts["what_to_do"].fillna(SMALL)
    districts["job_order"] = districts["what_to_do"].map(JOBS.index)
    districts["city_area"] = districts["city_area"].fillna("No")
    plan["outside_cities"] = (plan["city_area"] == "No").astype(int)
    columns = ["district_id", "place", "outside_cities", "users", "merchants", "payments"]
    columns += ["payments_per_merchant_day", "most_new", "before_all", "before_outside_cities"]
    return states, quarters, districts.drop(columns="state"), plan[columns], names


def facts(states, names):
    key = names.set_index(["state", "district"])["district_id"]
    table = long[long["t"] >= NUMBER["2021 Q1"]].join(key, on=["state", "district"])
    table = table.rename(columns={"t": "quarter_id"})
    by_district = table[["district_id", "quarter_id", "users", "merchants", "payments"]]

    kinds = {"business": "To businesses", "person_to_person": "Person to person", "bills": "Bills"}
    wide = pd.read_csv(DATA / "state_quarter.csv").drop(columns="payments")
    by_type = wide.melt(["state", "quarter"], list(kinds), "payment_type", "payments")
    by_type["payment_type"] = by_type["payment_type"].map(kinds)
    by_type["state_id"] = by_type["state"].map(states.set_index("state")["state_id"])
    by_type["quarter_id"] = by_type["quarter"].map(NUMBER)
    by_type = by_type[by_type["quarter_id"] >= NUMBER["2021 Q1"]].dropna()
    return by_district.dropna(), by_type[["state_id", "quarter_id", "payment_type", "payments"]]


def results():
    active = pd.read_csv(OUTPUTS / "registered_and_active.csv")
    active.insert(0, "quarter_id", active["quarter"].map(NUMBER))
    active = active.drop(columns=["active_share", "not_active_million"])

    methods = pd.read_csv(OUTPUTS / "effect_by_method.csv").rename_axis("order").reset_index()
    parts = pd.read_csv(OUTPUTS / "effect_by_group.csv")
    parts = parts.rename(columns={"part": "districts_with", "from": "period_start"})
    parts["part_order"] = parts.groupby("period_start").cumcount()

    lists = pd.read_csv(OUTPUTS / "list_test.csv")
    lists = lists.rename(columns={"list": "list_name", "from": "list_made_in"})
    lists["list_order"] = lists["list_name"].map(list(LISTS).index)
    lists["list_name"] = lists["list_name"].map(LISTS)

    chance = pd.read_csv(OUTPUTS / "pilot_chance.csv")
    chance["districts"] = 2 * chance["pairs"]
    chance["real_change"] = (
        chance["real_change_percent"].map("{:.0f}% more ".format) + chance["what"]
    )
    chance = chance[chance["real_change"].isin(PILOT_LINES)]
    chance = chance.groupby(["real_change", "districts"], as_index=False)["noticed"].mean()
    return {
        "active_merchants": active,
        "effect_by_method": methods,
        "effect_by_group": parts,
        "list_test": lists,
        "pilot_chance": chance,
    }


CHOICES = {
    "choice_people": ("people", [500, 1000, 2000, 5000, 10000, 15000, 20000]),
    "choice_cities": ("big_cities", ["Leave out", "Include"]),
    "choice_per_month": ("new_per_person_month", [6, 10, 14, 20, 30]),
    "choice_cost": ("cost_per_person_month", [15000, 20000, COST_PER_PERSON_MONTH, 30000, 40000]),
    "choice_active": ("active_share", [0.1, 0.21, 0.3, 0.4, 0.5, 0.6]),
    "choice_revenue": ("revenue_per_active_month", [50, 100, 200, 330, 500]),
}

if __name__ == "__main__":
    states, quarters, districts, plan, names = dimensions()
    by_district, by_type = facts(states, names)
    tables = {
        "dim_state": states,
        "dim_quarter": quarters[quarters["quarter_id"] >= NUMBER["2021 Q1"]],
        "dim_district": districts,
        "fact_plan": plan,
        "fact_district_quarter": by_district.astype("int64"),
        "fact_payment_type": by_type.astype({"payments": "int64"}),
        **results(),
    }
    for name, (column, values) in CHOICES.items():
        tables[name] = pd.DataFrame({column: values})
    for name, table in tables.items():
        table.to_csv(POWERBI_DATA / f"{name}.csv", index=False, float_format="%.6g")
        print(f"{name}: {len(table):,} rows, {', '.join(table.columns)}")
    newest = by_district[by_district["quarter_id"] == NOW]
    assert newest["merchants"].sum() == long.loc[long["t"] == NOW, "merchants"].sum()
