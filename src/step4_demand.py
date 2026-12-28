"""Step 4. Two ways to choose districts: count users or count payments.

Usual rule:    users per merchant. Many users, few merchants.
This project:  payments per merchant and day. Many payments, few merchants.
The second is the first multiplied by the payments a user makes per day.
"""

import numpy as np
import pandas as pd

from config import HIGH_FROM, LATER, LIST_SIZE, LOW_BELOW, OUTPUTS, SIGN_UP, WHY
from panel import NOW, NUMBER, days, demand, large, merchants, payments, same_borders, state, users


def groups():
    """Three kinds of districts by payments per merchant and day."""
    chosen = large(NOW)
    level = demand(NOW)[chosen]
    kind = pd.cut(level, [0, LOW_BELOW, HIGH_FROM, np.inf], right=False)
    kind = kind.cat.rename_categories([WHY, LATER, SIGN_UP])
    table = pd.DataFrame(
        {
            "districts": level.groupby(kind, observed=True).size(),
            "merchants": merchants[NOW][chosen].groupby(kind, observed=True).sum(),
            "payments": payments[NOW][chosen].groupby(kind, observed=True).sum(),
        }
    )
    table["payments_per_merchant_day"] = table["payments"] / table["merchants"] / days(NOW)
    for column in ("merchants", "payments"):
        table[f"share_of_{column}"] = table[column] / table[column].sum()
    table = table.astype({"merchants": "int64", "payments": "int64"})
    return table.iloc[::-1].rename_axis("what_to_do")


def ranking():
    """Is a ranking still right some years later? Compared for both rules."""
    rows = []
    for start in ("2022 Q3", "2023 Q3", "2024 Q3", "2025 Q3"):
        a = NUMBER[start]
        chosen = same_borders(a - 4, NOW) & large(a)
        rules = {
            "Payments per merchant": demand,
            "Users per merchant": lambda t: users[t] / merchants[t],
        }
        for name, rule in rules.items():
            old, new = np.log(rule(a)[chosen]), np.log(rule(NOW)[chosen])
            inside = [x - x.groupby(state[chosen]).transform("mean") for x in (old, new)]
            top = old.nlargest(LIST_SIZE).index
            rows.append(
                {
                    "rule": name,
                    "from": start,
                    "districts": int(chosen.sum()),
                    "rank_correlation": old.corr(new, method="spearman"),
                    "inside_states": inside[0].corr(inside[1], method="spearman"),
                    "of_first_100_still_there": len(
                        top.intersection(new.nlargest(LIST_SIZE).index)
                    ),
                    "merchants_growth_first_100": merchants[NOW][top].sum()
                    / merchants[a][top].sum()
                    - 1,
                    "merchants_growth_all": merchants[NOW][chosen].sum()
                    / merchants[a][chosen].sum()
                    - 1,
                }
            )
    return pd.DataFrame(rows)


def two_lists():
    """The first 100 districts by each rule today."""
    chosen = large(NOW)
    table = pd.DataFrame(
        {
            "payments_per_merchant_day": demand(NOW),
            "users_per_merchant": users[NOW] / merchants[NOW],
            "payments_per_user_day": payments[NOW] / users[NOW] / days(NOW),
        }
    )[chosen]
    lists = {
        "All districts": table.index,
        "Most users per merchant": table["users_per_merchant"].nlargest(LIST_SIZE).index,
        "Most payments per merchant": table["payments_per_merchant_day"].nlargest(LIST_SIZE).index,
    }
    rows = []
    for name, index in lists.items():
        areas = state[index].value_counts()
        rows.append(
            {
                "list": name,
                "districts": len(index),
                **table.loc[index].mean(),
                "states": areas.size,
                "largest_states": ", ".join(f"{s} {n}" for s, n in areas.head(4).items()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    by_state = pd.read_csv(OUTPUTS / "market_by_state.csv")
    columns = by_state[["payments_per_merchant_day", "business_per_merchant_day"]]
    link = columns.corr(method="spearman").iloc[0, 1]
    print(f"All payments and payments to businesses, rank correlation of states: {link:.2f}\n")
    tables = {"groups": groups(), "ranking": ranking(), "two_lists": two_lists()}
    for name, table in tables.items():
        table.to_csv(OUTPUTS / f"{name}.csv", index=name == "groups", float_format="%.5g")
        print(table.to_string(), "\n")
