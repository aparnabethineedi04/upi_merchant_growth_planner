"""Automatic checks. Run them with: pytest"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import panel  # noqa: E402
import step5_does_it_pay as effect  # noqa: E402
import step6_test_the_lists as lists  # noqa: E402
import step8_plan as planning  # noqa: E402
from config import MIN_MERCHANTS, MIN_USERS, SIGN_UP, WHY  # noqa: E402
from panel import NOW, NUMBER, QUARTERS  # noqa: E402

DATA, OUTPUTS, POWERBI = ROOT / "data", ROOT / "outputs", ROOT / "powerbi" / "data"


@pytest.fixture(scope="module")
def plan():
    return pd.read_csv(OUTPUTS / "district_plan.csv")


# ---------- data ----------


def test_districts_add_up_to_states_and_india():
    counts = ["payments", "users", "merchants"]
    newest = panel.long[panel.long["quarter"] == "2026 Q3"]
    state = pd.read_csv(DATA / "state_quarter.csv").query("quarter == '2026 Q3'")
    india = pd.read_csv(DATA / "india_quarter.csv").query("quarter == '2026 Q3'")
    assert (newest[counts].sum() == state[counts].sum()).all()
    assert (state[counts].sum() == india[counts].iloc[0]).all()


def test_merchants_match_the_company_filing():
    india = pd.read_csv(DATA / "india_quarter.csv").set_index("quarter")["merchants"] / 1e6
    filing = pd.read_csv(DATA / "reference" / "active_merchants.csv").set_index("quarter")
    known = filing["registered_million"].dropna()
    assert len(known) == 4
    assert (india[known.index] - known).abs().max() < 0.01


def test_quarters_are_complete_and_unique():
    assert len(QUARTERS) == 35 and QUARTERS[0] == "2018 Q1" and QUARTERS[NOW] == "2026 Q3"
    assert not panel.long.duplicated(["state", "district", "quarter"]).any()


def test_days_and_payments_per_merchant():
    assert [panel.days(NUMBER[q]) for q in ("2024 Q1", "2025 Q1", "2026 Q3")] == [91, 90, 92]
    row = panel.long.query("district == 'Pune' and quarter == '2026 Q3'").iloc[0]
    expected = row["payments"] / row["merchants"] / 92
    assert panel.demand(NOW)[("Maharashtra", "Pune")] == pytest.approx(expected)


def test_redrawn_districts_are_left_out():
    usable = panel.same_borders(NUMBER["2025 Q3"], NOW)
    assert not usable["Delhi"].any()  # new districts in 2026
    fall = panel.users[NOW] / panel.users[NOW - 1]
    assert (fall[usable] > 0.989).all()


def test_payments_to_businesses_are_more_than_own_merchants_receive():
    table = pd.read_csv(OUTPUTS / "reach.csv")
    assert table["at_least_paid_elsewhere"].between(0.3, 0.4).all()


# ---------- does it pay ----------


@pytest.fixture
def invented(monkeypatch):
    """240 districts in which 1% more merchants go with exactly 0.4% more payments."""
    random = np.random.default_rng(3)
    index = panel.users.index[:240]
    size = random.normal(0, 1, (240, 1))
    shops = 9 + size + np.cumsum(random.normal(0.03, 0.02, (240, 12)), axis=1)
    people = 12 + size + np.cumsum(random.normal(0.02, 0.01, (240, 12)), axis=1)
    pay = 5 + 2 * size + 0.4 * shops + 0.9 * people + random.normal(0, 0.01, (240, 12))
    for name, values in (("merchants", shops), ("users", people), ("payments", pay)):
        table = pd.DataFrame(np.exp(values), index=index, columns=range(20, 32))
        monkeypatch.setattr(effect, name, table)
    monkeypatch.setattr(effect, "state", panel.state[index])
    return pd.Series(True, index=index)


@pytest.mark.parametrize("how", [{}, {"trend": "district"}, {"cluster": "state"}])
def test_fair_comparison_finds_a_known_link(invented, how):
    slope, error = effect.before_and_after(invented, 20, 31, **how)[0]
    assert abs(slope - 0.4) < 3.5 * error and error < 0.05


def test_groups_get_their_own_result(invented):
    half = pd.Series(np.arange(240) % 2, index=invented.index)
    results = effect.before_and_after(invented, 20, 31, parts=half)
    assert set(results) == {0, 1}
    for slope, error in results.values():
        assert abs(slope - 0.4) < 3.5 * error


def test_regression_equals_least_squares():
    random = np.random.default_rng(4)
    x = np.column_stack([random.normal(size=200), np.ones(200)])
    y = x @ [2, 1] + random.normal(size=200)
    assert effect.regression(y, x)[0] == pytest.approx(np.linalg.lstsq(x, y, rcond=None)[0])


def test_percent_for_ten_percent_more_merchants():
    assert effect.as_percent(1, 0)["payments_change_percent"] == pytest.approx(10)
    assert effect.as_percent(0, 0.1)["low"] < 0 < effect.as_percent(0, 0.1)["high"]


def test_simple_chart_oversells_in_every_check():
    simple, same, fair = pd.read_csv(OUTPUTS / "effect_by_method.csv")["payments_change_percent"]
    others = pd.read_csv(OUTPUTS / "effect_other_choices.csv")
    assert simple > 3 * same > 3 * fair
    assert (others["high"] < simple / 2).all()


# ---------- test of the lists ----------


def test_choice_uses_only_old_facts(monkeypatch):
    start = NUMBER["2023 Q3"]
    before = lists.facts(start)
    for name in ("users", "merchants", "payments"):
        table = getattr(panel, name).copy()
        table[list(range(start + 1, NOW + 1))] = np.nan
        monkeypatch.setattr(lists, name, table)
        monkeypatch.setattr(panel, name, table)
    for name, values in lists.facts(start).items():
        pd.testing.assert_series_equal(before[name], values)


def test_list_by_payments_is_first_in_every_period():
    table = pd.read_csv(OUTPUTS / "list_test.csv")
    wide = table.pivot(index="from", columns="list", values="payments_per_new_merchant_day")
    assert len(wide) == 5 and (wide.idxmax(axis=1) == "Most payments per merchant").all()


# ---------- plan ----------


def test_plan_is_sorted_and_large_enough(plan):
    assert plan["place"].tolist() == list(range(1, len(plan) + 1))
    assert plan["payments_per_merchant_day"].is_monotonic_decreasing
    assert (plan["users"] >= MIN_USERS).all() and (plan["merchants"] >= MIN_MERCHANTS).all()
    assert plan.loc[plan["payments_per_merchant_day"] >= 10, "what_to_do"].eq(SIGN_UP).all()
    assert plan.loc[plan["payments_per_merchant_day"] < 5, "what_to_do"].eq(WHY).all()


def test_limit_and_big_cities(plan):
    assert (plan["most_new"] == plan["merchants"] // 10).all()
    outside = plan[plan["city_area"] == "No"]
    assert len(plan) - len(outside) == 41
    before = outside["most_new"].cumsum() - outside["most_new"]
    assert (before == outside["before_outside_cities"]).all()


def test_people_fill_the_first_places():
    small = pd.DataFrame({"most_new": [100, 0, 300, 500], "level": [9, 8, 7, 6]})
    small["most_new"] = small["most_new"] * planning.PER_PERSON
    filled = planning.fill(small, 250, "level") / planning.PER_PERSON
    assert filled.tolist() == [100, 0, 150, 0]


def test_first_wave(plan):
    table = pd.read_csv(OUTPUTS / "plan_comparison.csv")
    table = table[(table["people"] == 5000) & (table["where"] == "Outside the big cities")]
    level = table.set_index("rule")["payments_per_merchant_day"]
    assert level["Most payments per merchant"] > 1.8 * level["Spread evenly"]
    assert np.allclose(table["new_merchants"], 5000 * planning.PER_PERSON)


def test_cost_by_hand():
    table = pd.read_csv(OUTPUTS / "cost_per_active_merchant.csv").set_index("active_share")
    assert table.loc[0.5, "cost_per_active_merchant"] == pytest.approx(25_000 / 14 / 0.5, rel=1e-3)
    assert table.loc[0.5, "months_at_330_rupees"] == pytest.approx(25_000 / 14 / 165, rel=1e-3)


# ---------- pilot ----------


def test_pilot_is_honest():
    chance = pd.read_csv(OUTPUTS / "pilot_chance.csv")
    assert chance["false_alarms"].between(0.03, 0.07).all()
    chosen = chance[(chance["pairs"] == planning.PILOT_PAIRS) & (chance["what"] == "merchants")]
    assert (chosen.loc[chosen["real_change_percent"] == 5, "noticed"] > 0.8).all()


def test_pilot_districts(plan):
    table = pd.read_csv(OUTPUTS / "pilot_districts.csv")
    assert len(table) == 90 and not table.duplicated(["state", "district"]).any()
    assert (table.groupby("pair")["group"].nunique() == 2).all()
    assert (table.groupby("pair")["what_to_do"].nunique() == 1).all()
    assert (table.loc[table["group"] == "As before", "people"] == 0).all()
    limit = table.merge(plan, on=["state", "district"])["most_new"]
    assert (table["people"].to_numpy() * planning.PER_PERSON <= limit + planning.PER_PERSON).all()


# ---------- report, SQL and workbook ----------


def test_report_tables_fit_together():
    district = pd.read_csv(POWERBI / "dim_district.csv")
    fact = pd.read_csv(POWERBI / "fact_district_quarter.csv")
    by_type = pd.read_csv(POWERBI / "fact_payment_type.csv")
    state = pd.read_csv(POWERBI / "dim_state.csv")
    quarter = pd.read_csv(POWERBI / "dim_quarter.csv")
    assert district["district_id"].is_unique and state["state_id"].is_unique
    assert fact["district_id"].isin(district["district_id"]).all()
    assert fact["quarter_id"].isin(quarter["quarter_id"]).all()
    assert by_type["state_id"].isin(state["state_id"]).all()
    now = fact["quarter_id"] == NOW
    assert (
        fact.loc[now, "payments"].sum() == by_type.query(f"quarter_id == {NOW}")["payments"].sum()
    )


def test_sql_and_python_agree(plan):
    answer = pd.read_csv(OUTPUTS / "sql" / "q08.csv")
    outside = plan[plan["city_area"] == "No"]
    filled = planning.fill(outside, 5000, "payments_per_merchant_day")
    filled = filled.groupby(outside["state"]).sum()
    assert (answer.set_index("state")["new_merchants"] - filled[filled > 0]).abs().max() < 1
    assert len(list((OUTPUTS / "sql").glob("q*.csv"))) == 10


def workbook():
    book = load_workbook(ROOT / "excel" / "merchant_plan.xlsx", data_only=True)
    if book["Plan"]["J4"].value is None:
        pytest.skip("open and save the workbook once in Excel, so that it holds values")
    return book


def test_workbook_equals_python(plan):
    sheet = workbook()["Plan"]
    planned = [sheet[f"L{r}"].value for r in range(16, 16 + len(plan))]
    outside = plan[plan["city_area"] == "No"]
    target = planning.fill(outside, sheet["D4"].value, "payments_per_merchant_day")
    assert np.allclose(planned, target.reindex(plan.index, fill_value=0))


def test_workbook_checks_itself():
    book = workbook()
    results = [row[3].value for row in book["Checks"].iter_rows(min_row=5) if row[0].value]
    assert len(results) == 8 and set(results) == {"OK"}
    for sheet in book:
        for row in sheet.iter_rows(values_only=True):
            assert not any(isinstance(v, str) and v.startswith("#") for v in row)
