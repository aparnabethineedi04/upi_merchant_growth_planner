"""Step 11. Charts for the README. All numbers come from the saved result files."""

import logging

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch

from config import (
    COST_PER_PERSON_MONTH,
    DEEP,
    GREY,
    IMAGES,
    REVENUE_PER_ACTIVE_MONTH,
    INK,
    LIGHT,
    MID,
    NEW_MERCHANTS_PER_PERSON_MONTH,
    OUTPUTS,
    PALE,
    ROSE,
    SMALL_SHOP_REVENUE,
    TEAL,
)
from panel import NOW, NUMBER, demand, large, merchants, same_borders

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
plt.rcParams.update(
    {
        "font.family": ["Carlito", "Calibri", "Segoe UI", "DejaVu Sans"],
        "font.size": 13,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.edgecolor": MID,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": LIGHT,
        "axes.unicode_minus": False,
        "figure.dpi": 150,
        "savefig.dpi": 150,
    }
)

# place of every state on the tile map: short name, column, row
TILES = {
    "Jammu & Kashmir": ("JK", 2, 0),
    "Ladakh": ("LA", 3, 0),
    "Punjab": ("PB", 1, 1),
    "Chandigarh": ("CH", 2, 1),
    "Himachal Pradesh": ("HP", 3, 1),
    "Haryana": ("HR", 1, 2),
    "Delhi": ("DL", 2, 2),
    "Uttarakhand": ("UK", 3, 2),
    "Arunachal Pradesh": ("AR", 6, 2),
    "Rajasthan": ("RJ", 1, 3),
    "Uttar Pradesh": ("UP", 2, 3),
    "Bihar": ("BR", 3, 3),
    "Sikkim": ("SK", 4, 3),
    "Assam": ("AS", 5, 3),
    "Nagaland": ("NL", 6, 3),
    "Gujarat": ("GJ", 0, 4),
    "Madhya Pradesh": ("MP", 1, 4),
    "Chhattisgarh": ("CG", 2, 4),
    "Jharkhand": ("JH", 3, 4),
    "West Bengal": ("WB", 4, 4),
    "Meghalaya": ("ML", 5, 4),
    "Manipur": ("MN", 6, 4),
    "Dadra & Nagar Haveli & Daman & Diu": ("DD", 0, 5),
    "Maharashtra": ("MH", 1, 5),
    "Telangana": ("TS", 2, 5),
    "Odisha": ("OD", 3, 5),
    "Tripura": ("TR", 5, 5),
    "Mizoram": ("MZ", 6, 5),
    "Goa": ("GA", 0, 6),
    "Karnataka": ("KA", 1, 6),
    "Andhra Pradesh": ("AP", 2, 6),
    "Lakshadweep": ("LD", 0, 7),
    "Kerala": ("KL", 1, 7),
    "Tamil Nadu": ("TN", 2, 7),
    "Puducherry": ("PY", 3, 7),
    "Andaman & Nicobar Islands": ("AN", 5, 7),
}


def finish(fig, name, title, subtitle):
    height = fig.get_figheight()
    fig.suptitle(
        title,
        x=0.012,
        y=1 - 0.09 / height,
        ha="left",
        va="top",
        fontsize=19,
        fontweight="bold",
        color=DEEP,
    )
    fig.text(0.012, 1 - 0.48 / height, subtitle, ha="left", va="top", fontsize=13, color=GREY)
    fig.savefig(IMAGES / f"{name}.png", facecolor="white", metadata={"Software": None})
    plt.close(fig)


def active_merchants():
    """Registered merchants every quarter, active merchants where the company published them."""
    market = pd.read_csv(OUTPUTS / "market_by_quarter.csv").set_index("quarter")
    active = pd.read_csv(OUTPUTS / "registered_and_active.csv").set_index("quarter")
    quarters = market.loc["2023 Q1":].index
    x = np.arange(len(quarters))
    registered = market.loc[quarters, "merchants"] / 1e6
    place = [quarters.get_loc(q) for q in active.index]
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    fig.subplots_adjust(left=0.04, right=0.735, top=0.8, bottom=0.09)
    ax.fill_between(x, 0, registered, color=LIGHT, lw=0)
    ax.plot(x, registered, color=MID, lw=3)
    right, end = x[-1] + 0.35, registered.iloc[-1]
    ax.text(0, registered.iloc[0] + 2.4, f"{registered.iloc[0]:.1f} million", fontweight="bold")
    ax.text(right, end - 1, f"{end:.1f} million", fontsize=15, fontweight="bold")
    ax.text(right, end - 4.4, "ever registered", color=GREY)
    lines = (
        ("monthly_active_million", ROSE, "active in a month", 1.7, 0.8),
        ("daily_active_million", TEAL, "active on a day", -3.6, -2.3),
    )
    for column, colour, text, above, shift in lines:
        first, last = active[column].iloc[0], active[column].iloc[-1]
        ax.plot(place, active[column], color=colour, lw=3.2, marker="o", ms=7.5, mec="w")
        ax.text(0, first + above, f"{first + 1e-6:.1f} million", fontweight="bold", color=colour)
        ax.text(
            right, last + shift, f"{last:.1f} million", fontsize=15, fontweight="bold", color=colour
        )
        ax.text(right + 2.35, last + shift, text, color=GREY)
    ax.set(xlim=(-0.2, x[-1] + 0.15), ylim=(0, 55), yticks=[])
    ax.set_xticks(x[::2], quarters[::2])
    ax.spines["left"].set_visible(False)
    ax.grid(visible=False)
    ax.tick_params(axis="x", length=0)
    finish(
        fig,
        "01_active_merchants",
        f"{end - registered.iloc[0]:.0f} million more sign ups, but not more merchants active in a month",
        "PhonePe merchants in India. Active means at least one payment received.",
    )


def draw_tiles(ax, values, small, colours, digits):
    low, high = values[~small].min(), values[~small].max()
    for name, (short, column, row) in TILES.items():
        grey = small[name]
        strength = 0 if grey else (values[name] - low) / (high - low)
        colour = "#F1F3F3" if grey else colours(strength)
        ax.add_patch(
            FancyBboxPatch(
                (column + 0.04, -row + 0.04),
                0.92,
                0.92,
                boxstyle="round,pad=0,rounding_size=0.1",
                facecolor=colour,
                edgecolor="none",
            )
        )
        ink = MID if grey else "white" if strength > 0.62 else INK
        ax.text(
            column + 0.5,
            -row + 0.5 + (0 if grey else 0.17),
            short,
            ha="center",
            va="center",
            color=ink,
        )
        if not grey:
            text = f"{values[name]:.{digits}f}"
            ax.text(
                column + 0.5,
                -row + 0.3,
                text,
                ha="center",
                va="center",
                color=ink,
                fontsize=14.5,
                fontweight="bold",
            )
    ax.set(xlim=(-0.05, 7.05), ylim=(-7.05, 1.05), aspect="equal")
    ax.axis("off")


def two_maps():
    """Counting users and counting payments point to different states."""
    state = pd.read_csv(OUTPUTS / "market_by_state.csv", index_col="state")
    small = state["merchants"] < 100_000
    rose = LinearSegmentedColormap.from_list("rose", ["#F8ECEE", "#D795A0", ROSE])
    teal = LinearSegmentedColormap.from_list("teal", ["#E6F3F3", "#7CC0C2", "#00777D"])
    fig, axes = plt.subplots(1, 2, figsize=(11, 7.1))
    fig.subplots_adjust(left=0.012, right=0.988, top=0.795, bottom=0.01, wspace=0.05)
    draw_tiles(axes[0], state["users_per_merchant"], small, rose, 0)
    draw_tiles(axes[1], state["business_per_merchant_day"], small, teal, 1)
    heads = (
        (
            "The usual rule: users per merchant",
            "Of the large states, Tamil Nadu and Gujarat come first",
        ),
        (
            "Payments to businesses per merchant and day",
            "Tamil Nadu and Gujarat fall back, Telangana leads",
        ),
    )
    for ax, (head, note) in zip(axes, heads):
        ax.text(0, 1.72, head, fontsize=15, fontweight="bold", va="bottom")
        ax.text(0, 1.27, note, color=GREY, va="bottom")
    finish(
        fig,
        "02_two_maps",
        "Count payments, not people",
        "One tile per state, 2026 Q3. Large: 1 million merchants or more. Grey: fewer than 0.1 million.",
    )


def more_merchants():
    """Three ways to ask the same question, and the fairest one for three kinds of districts."""
    method = pd.read_csv(OUTPUTS / "effect_by_method.csv")
    group = pd.read_csv(OUTPUTS / "effect_by_group.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7), width_ratios=[1.2, 1])
    fig.subplots_adjust(left=0.165, right=0.985, top=0.7, bottom=0.12, wspace=0.5)
    names = [
        "Simple chart:\nall districts",
        "Same district\nover time",
        "Same district,\nsame users",
    ]
    ax = axes[0]
    for y, (row, colour) in enumerate(zip(method.itertuples(), (ROSE, PALE, TEAL))):
        ax.barh(-y, row.payments_change_percent, color=colour, height=0.6)
        ax.plot([row.low, row.high], [-y, -y], color=INK, lw=1.4)
        value = f"{row.payments_change_percent:+.1f}%"
        ax.text(row.high + 0.25, -y, value, va="center", fontsize=16, fontweight="bold")
    ax.set_yticks([0, -1, -2], names)
    ax.set(xlim=(-0.5, 12.4), xticks=[])
    ax.axvline(0, color=INK, lw=1)
    ax.set_title("Three ways to compare", loc="left", fontsize=14, pad=10)

    ax = axes[1]
    kinds = ["Few payments per merchant", "Middle", "Many payments per merchant"]
    for y, (kind, colour) in enumerate(zip(kinds, (ROSE, PALE, TEAL))):
        part = group[group["part"] == kind].reset_index(drop=True)
        for k, row in part.iterrows():
            height = -y + 0.24 - 0.16 * k
            ax.plot([row["low"], row["high"]], [height] * 2, color=colour, lw=2.2, alpha=0.75)
            ax.scatter(row["payments_change_percent"], height, s=44, color=colour, zorder=3)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(
        [0, -1, -2], ["Few payments\nper merchant", "Middle", "Many payments\nper merchant"]
    )
    ax.set(xlim=(-2, 2.4), ylim=(-2.55, 0.55))
    ax.set_xticks([-1, 0, 1, 2], ["−1%", "0", "+1%", "+2%"])
    ax.set_title("Same users, by kind of district, four periods", loc="left", fontsize=14, pad=10)
    for ax in axes:
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
    axes[0].spines["bottom"].set_visible(False)
    finish(
        fig,
        "03_more_merchants",
        "More merchants, more payments? The simple chart oversells it",
        "How many more payments go together with 10% more merchants. Thin lines: 95% range.",
    )


def list_test():
    """Payments that went together with one more merchant, for lists made at five dates."""
    table = pd.read_csv(OUTPUTS / "list_test.csv")
    fig, ax = plt.subplots(figsize=(10.5, 5))
    fig.subplots_adjust(left=0.065, right=0.77, top=0.8, bottom=0.12)
    styles = (("Most payments per merchant", TEAL, 0.11), ("Most users per merchant", ROSE, -0.11))
    averages = {}
    for name, colour, shift in styles:
        part = table[table["list"] == name].reset_index(drop=True)
        value = part["payments_per_new_merchant_day"]
        averages[name] = value.mean()
        for x, row in part.iterrows():
            ax.plot([x - shift] * 2, [row["low"], row["high"]], color=colour, lw=2.4, alpha=0.5)
            ax.text(
                x - shift + (-0.09 if shift > 0 else 0.09),
                value[x],
                f"{value[x]:.1f}".replace("-", "−"),
                ha="right" if shift > 0 else "left",
                va="center",
                fontweight="bold",
                color=colour,
            )
        ax.scatter(part.index - shift, value, s=95, color=colour, zorder=3, edgecolor="white")
    ax.axhline(0, color=INK, lw=1)
    ax.set_xticks(range(5), table["from"].drop_duplicates())
    ax.set_xlabel("List made in this quarter, followed until 2026 Q3")
    ax.set(xlim=(-0.6, 4.6), ylim=(-1.6, 4.7), yticks=range(-1, 5))
    ax.grid(axis="x", visible=False)
    ours, usual = averages.values()
    ax.text(4.75, 3.0, "This project:\nmost payments\nper merchant", color=TEAL, fontweight="bold")
    ax.text(4.75, 0.2, "Usual rule:\nmost users\nper merchant", color=ROSE, fontweight="bold")
    finish(
        fig,
        "04_list_test",
        f"One more merchant went with {ours:.1f} more payments a day, on the usual list {usual:.1f}",
        "First 100 districts of each list. Lines show the 95% range. They overlap, so a pilot has to confirm it.",
    )


def ranking():
    start = NUMBER["2023 Q3"]
    chosen = same_borders(start - 4, NOW) & large(start)
    old, new = demand(start)[chosen], demand(NOW)[chosen]
    top = old.nlargest(100).index
    stayed = len(top.intersection(new.nlargest(100).index))
    more = merchants[NOW][top].sum() / merchants[start][top].sum() - 1
    everywhere = merchants[NOW][chosen].sum() / merchants[start][chosen].sum() - 1
    assert round(more, 2) == round(everywhere, 2) == 0.4
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.845, bottom=0.1)
    rest = old.index.difference(top)
    ax.scatter(old[rest], new[rest], s=26, color=MID, alpha=0.75, lw=0)
    ax.scatter(old[top], new[top], s=34, color=TEAL, alpha=0.85, lw=0)
    ax.set(xscale="log", yscale="log", xlim=(0.7, 22), ylim=(1.2, 32))
    for axis, ticks in ((ax.xaxis, (1, 2, 5, 10, 20)), (ax.yaxis, (2, 5, 10, 20))):
        axis.set_ticks(ticks, [str(t) for t in ticks])
        axis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Payments per merchant and day in 2023 Q3")
    ax.set_ylabel("Payments per merchant and day in 2026 Q3")
    ax.text(12.2, 8.9, "First 100\nof 2023", color=DEEP, fontweight="bold", fontsize=14)
    finish(
        fig,
        "05_ranking",
        f"After three years, {stayed} of the first 100 are still in the first 100",
        f"{chosen.sum()} districts. The number of merchants grew by 40%, in the first 100 as in all others.",
    )


def where_the_list_matters():
    plan = pd.read_csv(OUTPUTS / "plan_comparison.csv")
    plan = plan[plan["where"] == "Outside the big cities"]
    fig, ax = plt.subplots(figsize=(10.5, 5))
    fig.subplots_adjust(left=0.05, right=0.975, top=0.8, bottom=0.135)
    styles = {
        "Spread evenly": (MID, "Spread evenly over all districts", (480, 6.7)),
        "Most users per merchant": (ROSE, "Usual rule: most users per merchant", (480, 14.1)),
        "Most payments per merchant": (
            TEAL,
            "This project: most payments per merchant",
            (1100, 20.3),
        ),
    }
    for rule, (colour, text, place) in styles.items():
        part = plan[plan["rule"] == rule]
        values = part["payments_per_merchant_day"]
        ax.plot(part["people"], values, color=colour, lw=3.2, marker="o", ms=7.5, mec="white")
        ax.text(*place, text)
        for x, value in zip(part["people"], values):
            ours = rule == "Most payments per merchant"
            if ours or (x == 20_000 and rule == "Spread evenly"):
                shift = 0.65 if ours else -1.35
                colour_text = DEEP if ours else GREY
                ax.text(
                    x,
                    value + shift,
                    f"{value:.1f}",
                    ha="center",
                    fontweight="bold",
                    color=colour_text,
                )
    ax.set_xscale("log")
    ticks = [500, 1_000, 2_000, 5_000, 10_000, 20_000]
    ax.set_xticks(ticks, [f"{t:,}" for t in ticks])
    ax.minorticks_off()
    ax.set(xlim=(440, 23_500), ylim=(5, 23), yticks=[5, 10, 15, 20])
    ax.set_xlabel(
        "Additional salespeople, 14 new merchants per person and month, big cities left out"
    )
    ax.grid(axis="x", visible=False)
    finish(
        fig,
        "06_where_the_list_matters",
        "The list matters for the first wave, not for 20,000 people",
        "Payments per day of the merchants already there, in the districts the new people are sent to",
    )


def pilot():
    chance = pd.read_csv(OUTPUTS / "pilot_chance.csv")
    chance = chance.groupby(["what", "real_change_percent", "pairs"])["noticed"].mean()
    fig, ax = plt.subplots(figsize=(10.5, 4.9))
    fig.subplots_adjust(left=0.065, right=0.74, top=0.8, bottom=0.14)
    lines = [
        ("merchants", 5, TEAL, "5% more merchants", 3),
        ("payments", 3, PALE, "3% more payments", 0),
        ("payments", 1, ROSE, "1% more payments,\nthe upper end for\n10% more merchants", 0),
    ]
    for what, change, colour, text, nudge in lines:
        part = 100 * chance[what, change]
        ax.plot(2 * part.index, part, color=colour, lw=3.2, marker="o", ms=7.5, mec="white")
        ax.text(82, part.iloc[-1] + nudge, text, va="center")
    ax.axhline(80, color=GREY, lw=1.2, ls=(0, (4, 3)))
    ax.text(10, 81.5, "usual target: 80", color=GREY, fontsize=12)
    ax.axvline(30, color=GREY, lw=1.2, ls=(0, (1, 2)))
    ax.text(30.8, 24, "chosen: 30", color=GREY, fontsize=12)
    ax.set(xlim=(8, 81), ylim=(0, 105), yticks=[0, 20, 40, 60, 80, 100])
    ax.set_xticks([10, 20, 30, 40, 60, 80])
    ax.set_xlabel("Districts per group of the pilot, half of them get more salespeople")
    ax.set_ylabel("Pilots out of 100 that notice it")
    ax.grid(axis="x", visible=False)
    finish(
        fig,
        "07_pilot",
        "A pilot can count merchants. It cannot see one percent more payments",
        "Pilots replayed on nine past quarters with a known change added, one year each",
    )


def pay_back():
    share = np.linspace(0.08, 0.7, 200)
    cost = COST_PER_PERSON_MONTH / NEW_MERCHANTS_PER_PERSON_MONTH
    needed = cost / REVENUE_PER_ACTIVE_MONTH / 12
    fig, ax = plt.subplots(figsize=(10.5, 4.9))
    fig.subplots_adjust(left=0.07, right=0.975, top=0.79, bottom=0.14)
    ax.plot(100 * share, cost / share / REVENUE_PER_ACTIVE_MONTH, color=TEAL, lw=3.4)
    ax.plot(100 * share, cost / share / SMALL_SHOP_REVENUE, color=ROSE, lw=3.4)
    ax.text(
        58,
        40.5,
        f"₹{SMALL_SHOP_REVENUE} a month, assumed for a small shop",
        color=ROSE,
        fontweight="bold",
        ha="center",
    )
    text = f"₹{REVENUE_PER_ACTIVE_MONTH} a month, today's average"
    ax.text(58, 3.2, text, color=TEAL, fontweight="bold", ha="center")
    ax.axhline(12, color=GREY, lw=1.2, ls=(0, (4, 3)))
    ax.text(69.5, 12.8, "one year", ha="right", color=GREY)
    points = (
        (0.211, "If new merchants are like all\nregistered ones today (21%)", (22.5, 33)),
        (needed, f"Needed for one year: {needed:.0%}", (needed * 100 - 0.5, 18.6)),
    )
    for x, text, place in points:
        months = cost / x / REVENUE_PER_ACTIVE_MONTH
        ax.scatter(100 * x, months, s=130, color=DEEP, zorder=3, edgecolor="white", linewidth=1.5)
        ax.text(*place, f"{text}\n{months:.0f} months", va="center", linespacing=1.3)
    ax.set(xlim=(8, 70), ylim=(0, 60), yticks=[0, 12, 24, 36, 48, 60])
    ax.set_xticks(range(10, 71, 10), [f"{t}%" for t in range(10, 71, 10)])
    ax.set_xlabel("Share of new merchants that stay active")
    ax.set_ylabel("Months to earn back the cost")
    ax.grid(axis="x", visible=False)
    finish(
        fig,
        "08_pay_back",
        "The payback depends on how many new merchants stay active",
        f"Example: ₹{COST_PER_PERSON_MONTH:,} per salesperson and month, "
        f"{NEW_MERCHANTS_PER_PERSON_MONTH} new merchants a month. Revenue per active merchant:",
    )


if __name__ == "__main__":
    for chart in (
        active_merchants,
        two_maps,
        more_merchants,
        list_test,
        ranking,
        where_the_list_matters,
        pilot,
        pay_back,
    ):
        chart()
        print(chart.__name__, "saved")
