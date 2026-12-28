"""Step 6. Which list would have been the better one in the past?

Each list is made with the facts of one quarter. The quarters after it show how many more payments
went together with one more merchant in the districts of the list.
"""

import numpy as np
import pandas as pd

from config import LIST_SIZE, OUTPUTS
from panel import NOW, NUMBER, demand, growth, merchants, payments, users
from step5_does_it_pay import before_and_after, usable

STARTS = ("2022 Q3", "2023 Q1", "2023 Q3", "2024 Q1", "2024 Q3")


def facts(t):
    """What is known on the day the list is made."""
    return {
        "Most payments per merchant": demand(t),
        "Most users per merchant": users[t] / merchants[t],
        "Most users": users[t],
        "Fastest payment growth": growth(payments, t - 4, t),
    }


def brought(first):
    start = NUMBER[first]
    chosen = usable(start)
    rows = []
    for name, value in facts(start).items():
        top = value[chosen].nlargest(LIST_SIZE).index
        on_list = pd.Series(0, index=chosen.index[chosen])
        on_list[top] = 1
        slope, error = before_and_after(chosen, start, parts=on_list)[1]
        # 1% more merchants with slope percent more payments, turned into payments per merchant
        level = np.mean([demand(t)[top].mean() for t in range(start, NOW + 1)])
        rows.append(
            {
                "from": first,
                "list": name,
                "payments_per_new_merchant_day": slope * level,
                "low": (slope - 1.96 * error) * level,
                "high": (slope + 1.96 * error) * level,
                "payments_per_merchant_day_at_the_end": demand(NOW)[top].mean(),
                "payments_growth": payments[NOW][top].sum() / payments[start][top].sum() - 1,
            }
        )
    return rows


if __name__ == "__main__":
    table = pd.DataFrame([row for first in STARTS for row in brought(first)])
    table.to_csv(OUTPUTS / "list_test.csv", index=False, float_format="%.4f")
    print(table.round(2).to_string(index=False), "\n")
    wide = table.pivot(index="from", columns="list", values="payments_per_new_merchant_day")
    print(wide.round(2).to_string())
    print("\nBest list in every period:", wide.idxmax(axis=1).to_dict())
    print("Average:", wide.mean().round(2).to_dict())
