"""Step 2. Check the data before using it."""

import pandas as pd

from config import DATA, OUTPUTS, REFERENCE
from panel import (
    CLEAN_UP,
    NOW,
    NUMBER,
    QUARTERS,
    cities,
    large,
    long,
    merchants,
    metro,
    same_borders,
    users,
)

COUNTS = ["payments", "users", "merchants"]


def largest_gap(parts, total):
    """Largest difference between a sum and its published total, in percent."""
    both = parts[COUNTS].join(total[COUNTS], rsuffix="_total").dropna()
    both = both[both["merchants_total"] >= 1000]
    return max(100 * (both[c] / both[f"{c}_total"] - 1).abs().max() for c in COUNTS)


if __name__ == "__main__":
    state = pd.read_csv(DATA / "state_quarter.csv")
    india = pd.read_csv(DATA / "india_quarter.csv").set_index("quarter")
    checks = {}

    checks["Same district twice in a quarter"] = int(
        long.duplicated(["state", "district", "quarter"]).sum()
    )
    late = long[long["t"] >= NUMBER["2022 Q3"]]
    checks["Missing values since 2022 Q3"] = int(late[COUNTS].isna().any(axis=1).sum())

    by_state = long.groupby(["state", "quarter"])[COUNTS].sum()
    gap = largest_gap(by_state, state.set_index(["state", "quarter"]))
    checks["Largest gap between districts and their state, percent"] = round(gap, 3)
    gap = largest_gap(state.groupby("quarter")[COUNTS].sum(), india)
    checks["Largest gap between states and India, percent"] = round(gap, 3)

    filing = pd.read_csv(REFERENCE / "active_merchants.csv").set_index("quarter")
    known = filing["registered_million"].dropna()
    gap = (india.loc[known.index, "merchants"] / 1e6 - known).abs().max()
    checks["Largest gap to registered merchants in the filing and the press, million"] = round(
        gap, 3
    )

    fell = merchants[CLEAN_UP] < merchants[CLEAN_UP - 1] * 0.999
    checks["Districts where merchants fell in 2023 Q1, probably a clean up"] = int(fell.sum())
    new = users[NOW].notna() & users[NOW - 1].isna()
    checks["Districts that appear for the first time in 2026 Q3"] = int(new.sum())
    checks["Districts in 2026 Q3"] = int(users[NOW].notna().sum())
    checks["Districts with at least 2 lakh users and 5,000 merchants"] = int(large(NOW).sum())

    checks["Of these in or around one of the eight largest cities"] = int(
        (large(NOW) & metro).sum()
    )
    assert metro.sum() == len(cities), "a city district has another name in the data"

    windows = []
    for start, end in (("2022 Q3", "2026 Q3"), ("2023 Q3", "2026 Q3"), ("2024 Q3", "2026 Q3")):
        a, b = NUMBER[start], NUMBER[end]
        usable = same_borders(a - 4, b)
        windows.append((start, end, int(large(a).sum()), int((large(a) & usable).sum())))
    windows = pd.DataFrame(windows, columns=["from", "to", "large_districts", "same_borders"])

    table = pd.Series(checks, name="result").rename_axis("check").reset_index()
    table.to_csv(OUTPUTS / "data_checks.csv", index=False)
    windows.to_csv(OUTPUTS / "usable_districts.csv", index=False)
    print(f"{len(long):,} rows, {QUARTERS[0]} to {QUARTERS[-1]}\n")
    print(table.to_string(index=False), "\n")
    print(windows.to_string(index=False))
    assert checks["Same district twice in a quarter"] == 0
    assert checks["Largest gap between states and India, percent"] < 0.1
