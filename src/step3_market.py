"""Step 3. The market: what grew, how many merchants are active, how many are left to sign up."""

import numpy as np
import pandas as pd

from config import ALL_BUSINESSES, DATA, OUTPUTS, REFERENCE
from panel import NUMBER, days

COUNTS = ["business", "bills", "person_to_person", "payments", "users", "merchants"]


def add_ratios(table):
    t = table["quarter"].map(NUMBER)
    table["days"] = t.map(days)
    table["payments_per_user_day"] = table["payments"] / table["users"] / table["days"]
    table["payments_per_merchant_day"] = table["payments"] / table["merchants"] / table["days"]
    table["business_per_merchant_day"] = table["business"] / table["merchants"] / table["days"]
    table["users_per_merchant"] = table["users"] / table["merchants"]
    table["business_share"] = table["business"] / table["payments"]
    return table


def growth_split(india, start, end):
    """payments = users x payments per user. Logarithms split the growth into the two parts."""
    a, b = india.loc[start], india.loc[end]
    total = np.log(b["payments"] / a["payments"])
    from_users = np.log(b["users"] / a["users"])
    return {
        "from": start,
        "to": end,
        "payments_times": b["payments"] / a["payments"],
        "users_growth": b["users"] / a["users"] - 1,
        "merchants_growth": b["merchants"] / a["merchants"] - 1,
        "share_from_new_users": from_users / total,
        "share_from_more_payments_per_user": 1 - from_users / total,
    }


def reach(india):
    """Payments to businesses made with the app, and payments received by its own merchants."""
    table = pd.read_csv(REFERENCE / "merchant_payments.csv").drop(columns="source")
    made = [
        india.loc[row.first_quarter : row.last_quarter, "business"].sum() / 1e9
        for row in table.itertuples()
    ]
    table["made_with_the_app_billion"] = made
    # own merchants also receive payments from other apps, so the real gap is larger
    gap = 1 - table["received_by_merchants_billion"] / table["made_with_the_app_billion"]
    table["at_least_paid_elsewhere"] = gap
    return table


def left_to_sign_up(india):
    """Registered merchants against all trade and services merchants of India."""
    registered = india.loc["2026 Q3", "merchants"] / 1e6
    new = registered - india.loc["2025 Q3", "merchants"] / 1e6
    return pd.DataFrame(
        {
            "all_businesses_million": ALL_BUSINESSES,
            "registered_million": registered,
            "share": [registered / total for total in ALL_BUSINESSES],
            "left_million": [total - registered for total in ALL_BUSINESSES],
            "new_last_year_million": new,
        }
    )


if __name__ == "__main__":
    india = add_ratios(pd.read_csv(DATA / "india_quarter.csv")).drop(columns="state")
    india[COUNTS] = india[COUNTS].astype("int64")
    india.to_csv(OUTPUTS / "market_by_quarter.csv", index=False, float_format="%.6g")
    india = india.set_index("quarter")
    split = pd.DataFrame(
        [growth_split(india, start, "2026 Q3") for start in ("2022 Q3", "2023 Q3", "2025 Q3")]
    )
    split.to_csv(OUTPUTS / "growth_split.csv", index=False, float_format="%.4f")
    print(split.round(3).to_string(index=False), "\n")

    active = pd.read_csv(REFERENCE / "active_merchants.csv")
    active["registered_million"] = active["quarter"].map(india["merchants"]) / 1e6
    active["active_share"] = active["monthly_active_million"] / active["registered_million"]
    active["not_active_million"] = active["registered_million"] - active["monthly_active_million"]
    active.drop(columns="source").to_csv(
        OUTPUTS / "registered_and_active.csv", index=False, float_format="%.4f"
    )
    print(active.drop(columns="source").round(3).to_string(index=False), "\n")

    for name, table in (("reach", reach(india)), ("left_to_sign_up", left_to_sign_up(india))):
        table.to_csv(OUTPUTS / f"{name}.csv", index=False, float_format="%.4f")
        print(table.round(3).to_string(index=False), "\n")

    state = add_ratios(pd.read_csv(DATA / "state_quarter.csv"))
    now = state[state["quarter"] == "2026 Q3"].set_index("state")
    before = state[state["quarter"] == "2023 Q3"].set_index("state")
    for column in ("payments", "users", "merchants", "business"):
        now[f"{column}_growth_3_years"] = now[column] / before[column] - 1
    now = now.sort_values("merchants", ascending=False).drop(columns="quarter")
    now[COUNTS] = now[COUNTS].astype("int64")
    now.to_csv(OUTPUTS / "market_by_state.csv", float_format="%.6g")
    columns = ["merchants", "users_per_merchant", "business_per_merchant_day", "business_share"]
    print(now[columns].head(15).round(2).to_string())
