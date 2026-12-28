"""Step 7. How large must a pilot be? Replay it on past quarters, when nothing special happened.

The pilot has three layers: districts with many, a middle number of and few payments per merchant.
Each replay draws districts from one layer, pairs those with similar growth in the year before,
tosses a coin in every pair and compares the two halves one year later. Then a known change is
added to see how often the pilot would notice it.
"""

import numpy as np
import pandas as pd

from config import HIGH_FROM, LOW_BELOW, OUTPUTS, SEED
from panel import NOW, NUMBER, QUARTERS, demand, growth, large, merchants, metro, payments
from panel import same_borders

STARTS = range(NUMBER["2023 Q3"], NUMBER["2025 Q3"] + 1)
LAYERS = ("Many payments", "Middle", "Few payments")
REPLAYS = 600  # per start date and layer
LIMIT = {5: 2.776, 10: 2.262, 15: 2.145, 20: 2.093, 30: 2.045, 40: 2.023}  # t table, 5% error
CHANGES = (0.01, 0.02, 0.03, 0.05, 0.10)


def layer_shares():
    """Today's groups as shares of the ranking, so that they can be used in earlier years."""
    level = demand(NOW)[large(NOW) & ~metro]
    return (level >= HIGH_FROM).mean(), (level >= LOW_BELOW).mean()


def layer(start, usable, number):
    first, second = layer_shares()
    place = demand(start)[usable].rank(ascending=False, pct=True)
    low, high = ((0, first), (first, second), (second, 1))[number]
    return place.index[(place > low) & (place <= high)]


def replays(table, number, pairs, random):
    """Difference between the halves and its standard error, for many replays."""
    results = []
    for start in STARTS:
        usable = same_borders(start - 4, start + 4) & large(start) & ~metro
        pool = layer(start, usable, number)
        before = growth(table, start - 4, start)[pool].to_numpy()
        after = growth(table, start, start + 4)[pool].to_numpy()
        for _ in range(REPLAYS):
            drawn = random.choice(len(pool), 2 * pairs, replace=False)
            drawn = drawn[np.argsort(before[drawn])]
            difference = after[drawn[0::2]] - after[drawn[1::2]]
            difference = difference * random.choice([-1, 1], pairs)
            results.append((difference.mean(), difference.std(ddof=1) / np.sqrt(pairs)))
    return np.array(results).T


if __name__ == "__main__":
    random = np.random.default_rng(SEED)
    rows = []
    for what, table in (("merchants", merchants), ("payments", payments)):
        for number, name in enumerate(LAYERS):
            for pairs, limit in LIMIT.items():
                difference, error = replays(table, number, pairs, random)
                alarms = (np.abs(difference) > limit * error).mean()
                for change in CHANGES:
                    noticed = (difference + np.log1p(change) > limit * error).mean()
                    rows.append((what, name, pairs, 100 * change, noticed, alarms))
    columns = ["what", "layer", "pairs", "real_change_percent", "noticed", "false_alarms"]
    table = pd.DataFrame(rows, columns=columns)
    table.to_csv(OUTPUTS / "pilot_chance.csv", index=False, float_format="%.4f")
    print(f"{len(STARTS)} start dates, {QUARTERS[STARTS[0]]} to {QUARTERS[STARTS[-1]]}\n")
    wide = table.pivot(
        index=["what", "layer", "real_change_percent"], columns="pairs", values="noticed"
    )
    print(wide.round(2).to_string())
    print("\nFalse alarms:", table["false_alarms"].min(), "to", table["false_alarms"].max())
