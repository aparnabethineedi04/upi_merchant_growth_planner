"""Step 5. Do more merchants go together with more payments?

Simple chart:   districts with more merchants against districts with fewer.
Same district:  every district before and after, next to other districts of its state in the same
                quarter.
Same users:     the same, with the number of users held constant.
"""

import numpy as np
import pandas as pd

from config import OUTPUTS
from panel import NOW, NUMBER, demand, large, merchants, payments, same_borders, state, users

MORE = np.log(1.1)  # everything is shown for 10% more merchants
START = NUMBER["2022 Q3"]
SOUTH = ["Telangana", "Andhra Pradesh", "Karnataka"]


def as_percent(slope, error):
    """Difference in payments that goes with 10% more merchants, with a 95% range."""
    low, middle, high = (100 * np.expm1(MORE * (slope + k * error)) for k in (-1.96, 0, 1.96))
    return {"payments_change_percent": middle, "low": low, "high": high}


def regression(y, x, cluster=None):
    """Least squares. Errors allow for noise that differs between districts or repeats in one."""
    x = np.asarray(x, float)
    inverse = np.linalg.inv(x.T @ x)
    slope = inverse @ x.T @ y
    score = x * (y - x @ slope)[:, None]
    if cluster is not None:
        score = pd.DataFrame(score).groupby(np.asarray(cluster)).sum().to_numpy()
    n = len(score)
    error = np.sqrt(np.diag(inverse @ score.T @ score @ inverse) * n / (n - 1))
    return slope, error


def simple_chart():
    k = large(NOW)
    x = np.column_stack([np.log(merchants[NOW][k]), np.ones(k.sum())])
    slope, error = regression(np.log(payments[NOW][k]).to_numpy(), x)
    return (slope[0], error[0]), int(k.sum())


def remove_averages(table, columns, groups, trend=None):
    """Take out the average of every group, and with trend also a straight line per district."""
    values = table[columns].copy()
    if trend is not None:
        time = table["quarter"] - table["quarter"].mean()
        spread = (time**2).groupby(table[trend]).transform("sum")
    for _ in range(2000):
        before = values.to_numpy(copy=True)
        for group in groups:
            values -= values.groupby(table[group]).transform("mean")
        if trend is not None:
            slope = (
                values.mul(time, axis=0).groupby(table[trend]).transform("sum").div(spread, axis=0)
            )
            values -= slope.mul(time, axis=0)
        if np.abs(values.to_numpy() - before).max() < 1e-9:
            return values
    raise RuntimeError("averages did not settle")


def before_and_after(
    chosen,
    start,
    end=NOW,
    parts=None,
    same_users=True,
    lag=0,
    area=None,
    trend=None,
    cluster="district",
):
    """Same district over time. With parts, every group of districts gets its own result."""
    if parts is None:
        parts = pd.Series(0, index=chosen.index[chosen])
    place = state[chosen] if area is None else area[chosen]
    rows = [
        pd.DataFrame(
            {
                "payments": np.log(payments[t][chosen]),
                "merchants": np.log(merchants[t - lag][chosen]),
                "users": np.log(users[t][chosen]),
                "district": np.arange(chosen.sum()),
                "state": state[chosen],
                "area": place + str(t),
                "quarter": t,
                "part": parts,
            }
        )
        for t in range(start, end + 1)
    ]
    table = pd.concat(rows, ignore_index=True)
    names, columns = sorted(table["part"].unique()), []
    kinds = ("merchants", "users") if same_users else ("merchants",)
    for name in names:
        for kind in kinds:
            columns.append(f"{kind}{name}")
            table[columns[-1]] = table[kind] * (table["part"] == name)
    values = remove_averages(table, ["payments", *columns], ["district", "area"], trend)
    slope, error = regression(values["payments"].to_numpy(), values[columns], table[cluster])
    step = len(kinds)
    return {name: (slope[step * i], error[step * i]) for i, name in enumerate(names)}


def usable(start):
    """Large districts with the same borders from the year before the start until today."""
    return same_borders(start - 4, NOW) & large(start)


def other_choices():
    """Does the result depend on how it is measured?"""
    k = usable(START)
    south = state.isin(SOUTH)
    everywhere = pd.Series("", index=state.index)
    tests = {
        "Main result": (k, {}),
        "Errors that repeat inside a whole state": (k, {"cluster": "state"}),
        "Compared with all of India, not with the own state": (k, {"area": everywhere}),
        "Own trend for every district": (k, {"trend": "district"}),
        "Merchants signed up a year earlier": (k, {"lag": 4}),
        "Without Telangana, Andhra Pradesh and Karnataka": (k & ~south, {}),
        "Only these three states": (k & south, {}),
    }
    rows = [
        {
            "test": name,
            "districts": int(c.sum()),
            **as_percent(*before_and_after(c, START, **how)[0]),
        }
        for name, (c, how) in tests.items()
    ]
    for first in ("2021 Q3", "2023 Q1", "2023 Q3", "2024 Q3"):
        c = usable(NUMBER[first])
        result = as_percent(*before_and_after(c, NUMBER[first])[0])
        rows.append({"test": f"Period starts in {first}", "districts": int(c.sum()), **result})
    return pd.DataFrame(rows)


def by_group():
    """Thirds of the districts by payments per merchant at the start, for four periods."""
    names = {0: "Few payments per merchant", 1: "Middle", 2: "Many payments per merchant"}
    rows = []
    for first in ("2021 Q3", "2022 Q3", "2023 Q3", "2024 Q3"):
        a = NUMBER[first]
        chosen = usable(a)
        third = pd.qcut(demand(a)[chosen], 3, labels=False)
        for part, estimate in before_and_after(chosen, a, parts=third).items():
            size = int((third == part).sum())
            rows.append(
                {"from": first, "part": names[part], "districts": size, **as_percent(*estimate)}
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    simple, districts = simple_chart()
    k = usable(START)
    ladder = [
        ("Simple chart, all districts", districts, simple),
        ("Same district over time", k.sum(), before_and_after(k, START, same_users=False)[0]),
        ("Same district, same users", k.sum(), before_and_after(k, START)[0]),
    ]
    methods = pd.DataFrame(
        [{"comparison": n, "districts": d, **as_percent(*r)} for n, d, r in ladder]
    )
    tables = {
        "effect_by_method": methods,
        "effect_other_choices": other_choices(),
        "effect_by_group": by_group(),
    }
    for name, table in tables.items():
        table.to_csv(OUTPUTS / f"{name}.csv", index=False, float_format="%.3f")
        print(table.round(2).to_string(index=False), "\n")
