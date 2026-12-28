"""Step 8. The list of districts, a plan for new salespeople, a pilot, and the cost per merchant."""

import numpy as np
import pandas as pd

from config import (
    ACTIVE_SHARE,
    COST_PER_PERSON_MONTH,
    HIGH_FROM,
    REVENUE_PER_ACTIVE_MONTH,
    LATER,
    LOW_BELOW,
    MOST_NEW,
    NEW_MERCHANTS_PER_PERSON_MONTH,
    OUTPUTS,
    REFERENCE,
    SALES_STAFF,
    SEED,
    SIGN_UP,
    SMALL_SHOP_REVENUE,
    WHY,
)
from panel import NOW, days, demand, large, merchants, metro, payments, same_borders, users

PER_PERSON = 12 * NEW_MERCHANTS_PER_PERSON_MONTH  # new merchants per person and year
STAFF = (500, 1_000, 2_000, 5_000, 10_000, 20_000)
PILOT_PAIRS = 15  # per layer
PILOT_GOAL = 0.05  # more merchants than usual


def district_list():
    """All large districts, most payments per merchant first."""
    zones = pd.read_csv(REFERENCE / "state_zone.csv", index_col="state")["zone"]
    same = same_borders(NOW - 4, NOW)
    table = pd.DataFrame(
        {
            "city_area": np.where(metro, "Yes", "No"),
            "users": users[NOW],
            "merchants": merchants[NOW],
            "payments": payments[NOW],
            "users_per_merchant": users[NOW] / merchants[NOW],
            "payments_per_user_day": payments[NOW] / users[NOW] / days(NOW),
            "payments_per_merchant_day": demand(NOW),
            "payments_growth_last_year": (payments[NOW] / payments[NOW - 4] - 1).where(same),
            "merchants_growth_last_year": (merchants[NOW] / merchants[NOW - 4] - 1).where(same),
            "most_new": np.floor(MOST_NEW * merchants[NOW]),
        }
    )[large(NOW)].sort_values("payments_per_merchant_day", ascending=False)
    level = table["payments_per_merchant_day"]
    table["what_to_do"] = np.select([level >= HIGH_FROM, level < LOW_BELOW], [SIGN_UP, WHY], LATER)
    # how many new merchants the districts further up can take, with and without the big cities
    outside = table["most_new"].where(table["city_area"] == "No", 0)
    table["before_all"] = table["most_new"].cumsum() - table["most_new"]
    table["before_outside_cities"] = outside.cumsum() - outside
    counts = ["users", "merchants", "payments", "most_new", "before_all", "before_outside_cities"]
    table[counts] = table[counts].astype("int64")
    table.insert(0, "zone", table.index.get_level_values("state").map(zones))
    table.insert(0, "place", np.arange(1, len(table) + 1))
    return table.reset_index()


def fill(plan, people, order):
    """Send people to the districts in this order until everybody has enough to do."""
    target = people * PER_PERSON
    ordered = plan.sort_values(order, ascending=False, kind="stable")
    before = ordered["most_new"].cumsum() - ordered["most_new"]
    return (target - before).clip(lower=0).clip(upper=ordered["most_new"]).reindex(plan.index)


def compare_plans(plan):
    """The same number of people, sent by three rules, outside the big cities or everywhere."""
    rows = []
    for where, part in (("Outside the big cities", plan[plan["city_area"] == "No"]), ("All", plan)):
        for people in STAFF:
            ways = {
                "Most payments per merchant": fill(part, people, "payments_per_merchant_day"),
                "Most users per merchant": fill(part, people, "users_per_merchant"),
                "Spread evenly": people * PER_PERSON * part["most_new"] / part["most_new"].sum(),
            }
            for name, new in ways.items():
                by_state = new.groupby(part["state"]).sum()
                rows.append(
                    {
                        "where": where,
                        "people": people,
                        "rule": name,
                        "districts": int((new > 0).sum()),
                        "new_merchants": new.sum(),
                        "payments_per_merchant_day": np.average(
                            part["payments_per_merchant_day"], weights=new
                        ),
                        "states": int((by_state > 0).sum()),
                        "largest_state": by_state.idxmax(),
                        "share_of_largest_state": by_state.max() / new.sum(),
                    }
                )
    return pd.DataFrame(rows)


def pilot_districts(plan):
    """Draw a pilot the same way as the replays in step 7. A coin decides who gets more people."""
    random = np.random.default_rng(SEED)
    layers = []
    for name in (SIGN_UP, LATER, WHY):
        usable = plan["merchants_growth_last_year"].notna() & (plan["city_area"] == "No")
        pool = plan[(plan["what_to_do"] == name) & usable]
        drawn = pool.iloc[random.choice(len(pool), 2 * PILOT_PAIRS, replace=False)]
        drawn = drawn.sort_values("merchants_growth_last_year").reset_index(drop=True)
        first = np.repeat(random.random(PILOT_PAIRS) < 0.5, 2)
        drawn["pair"] = drawn.index // 2 + 1 + len(layers) * PILOT_PAIRS
        drawn["group"] = np.where(first == (drawn.index % 2 == 0), "More people", "As before")
        layers.append(drawn)
    table = pd.concat(layers, ignore_index=True)
    more = table["group"] == "More people"
    people = np.ceil(PILOT_GOAL * table["merchants"] / PER_PERSON)
    table["people"] = people.where(more, 0).astype(int)
    columns = ["what_to_do", "pair", "group", "district", "state", "merchants"]
    columns += ["merchants_growth_last_year", "people"]
    return table.sort_values(["pair", "group"], ascending=[True, False])[columns]


def cost_table():
    """What one active merchant costs, and how long it takes to earn that back."""
    cost = COST_PER_PERSON_MONTH / NEW_MERCHANTS_PER_PERSON_MONTH
    table = pd.DataFrame({"active_share": [0.1, 0.2, ACTIVE_SHARE, 0.3, 0.4, 0.5, 0.6]})
    table["cost_per_new_merchant"] = cost
    table["cost_per_active_merchant"] = cost / table["active_share"]
    for revenue in (REVENUE_PER_ACTIVE_MONTH, SMALL_SHOP_REVENUE):
        table[f"months_at_{revenue}_rupees"] = table["cost_per_active_merchant"] / revenue
    return table


def check_filing_numbers():
    """The rounded numbers in config.py have to follow from the published ones."""
    active = pd.read_csv(OUTPUTS / "registered_and_active.csv").set_index("quarter")
    now, before = active.loc["2026 Q3"], active.loc["2025 Q3"]
    new = now["registered_million"] - before["registered_million"]
    per_person = new * 1e6 / SALES_STAFF / 12
    revenue = 2161.1e7 / 6 / (now["monthly_active_million"] * 1e6)
    assert round(per_person) == NEW_MERCHANTS_PER_PERSON_MONTH
    assert round(now["active_share"], 2) == ACTIVE_SHARE
    assert round(revenue, -1) == REVENUE_PER_ACTIVE_MONTH
    numbers = {
        "new merchants per person and month": per_person,
        "active share": now["active_share"],
        "revenue per active merchant and month": revenue,
        "new registrations for 1 million active merchants, million": 1 / now["active_share"],
        "share of inactive merchants to bring back for the same": 1 / now["not_active_million"],
    }
    return pd.Series(numbers, name="value").rename_axis("number").reset_index()


if __name__ == "__main__":
    plan = district_list()
    plan.to_csv(OUTPUTS / "district_plan.csv", index=False, float_format="%.5g")
    columns = ["place", "district", "state", "city_area", "merchants", "payments_per_merchant_day"]
    print(plan[columns].head(15).round(1).to_string(index=False), "\n")
    outside = plan["city_area"] == "No"
    for name, part in (("everywhere", plan), ("outside the big cities", plan[outside])):
        print(f"People the plan can use {name}: {part['most_new'].sum() / PER_PERSON:,.0f}")

    tables = {
        "plan_comparison": compare_plans(plan),
        "pilot_districts": pilot_districts(plan),
        "cost_per_active_merchant": cost_table(),
        "filing_numbers": check_filing_numbers(),
    }
    for name, table in tables.items():
        table.to_csv(OUTPUTS / f"{name}.csv", index=False, float_format="%.5g")
        if name != "pilot_districts":
            print("\n", table.round(3).to_string(index=False))
    pilot = tables["pilot_districts"].groupby(["what_to_do", "group"], sort=False)
    print("\n", pilot[["merchants", "people"]].sum())
