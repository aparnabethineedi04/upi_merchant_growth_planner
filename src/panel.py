"""The district data as wide tables: one row per district, one column per quarter."""

import numpy as np
import pandas as pd

from config import DATA, MIN_MERCHANTS, MIN_USERS, REFERENCE

long = pd.read_csv(DATA / "district_quarter.csv")
QUARTERS = sorted(long["quarter"].unique())
NUMBER = {quarter: n for n, quarter in enumerate(QUARTERS)}  # 2018 Q1 = 0
NOW = len(QUARTERS) - 1
long["t"] = long["quarter"].map(NUMBER)


def wide(column):
    table = long.pivot(index=["state", "district"], columns="t", values=column)
    return table.astype(float).replace(0, np.nan)


users, merchants, payments = wide("users"), wide("merchants"), wide("payments")
state = pd.Series(users.index.get_level_values("state"), index=users.index)
cities = pd.read_csv(REFERENCE / "metro_districts.csv")
metro = pd.Series(
    users.index.isin(pd.MultiIndex.from_frame(cities[["state", "district"]])), users.index
)
CLEAN_UP = NUMBER["2023 Q1"]  # merchant counts were cleaned in this quarter


def days(t):
    """Days in the quarter."""
    quarter = pd.Period(QUARTERS[t].replace(" ", ""))
    return (quarter.end_time - quarter.start_time).days + 1


def demand(t):
    """Payments made with the app in the district, per registered merchant and day."""
    return payments[t] / merchants[t] / days(t)


def growth(table, start, end):
    return np.log(table[end] / table[start])


def large(t):
    return (users[t] >= MIN_USERS) & (merchants[t] >= MIN_MERCHANTS)


def same_borders(start, end):
    """True for districts whose counts never jump, which happens when borders are redrawn."""
    quarters = list(range(start + 1, end + 1))
    steps = {
        name: np.log(table).diff(axis=1)[quarters]
        for name, table in (("users", users), ("merchants", merchants), ("payments", payments))
    }
    usual = [t for t in quarters if t != CLEAN_UP]
    jumps = (
        (steps["users"] < -0.01).any(axis=1)
        | (steps["users"] > 0.3).any(axis=1)
        | (steps["merchants"][usual] < -0.02).any(axis=1)
        | (steps["merchants"] > 0.4).any(axis=1)
        | (steps["payments"] < -0.25).any(axis=1)
        | (steps["payments"] > 0.6).any(axis=1)
    )
    complete = pd.concat(
        [t[list(range(start, end + 1))] for t in (users, merchants, payments)], axis=1
    )
    return ~jumps & complete.notna().all(axis=1)
