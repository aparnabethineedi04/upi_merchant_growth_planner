"""Step 12. Build the Excel planner. All calculated cells are live formulas."""

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import DataBarRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

from config import (
    ACTIVE_SHARE,
    COST_PER_PERSON_MONTH,
    DEEP,
    GREY,
    REVENUE_PER_ACTIVE_MONTH,
    INK,
    LATER,
    MOST_NEW,
    NEW_MERCHANTS_PER_PERSON_MONTH,
    OUTPUTS,
    PALE,
    ROOT,
    ROSE,
    SIGN_UP,
    TEAL,
    WHY,
)

FONT = "Arial"
FIRST = 16  # first district on the sheet Plan
PLAN, COST, STATES = "Plan", "Cost", "States"

thin = Side(style="thin", color="D3DCDC")
line = Border(bottom=thin)


def fill(colour):
    return PatternFill("solid", start_color=colour.lstrip("#"))


INPUT, HEAD, SOFT = fill("#FFF3D6"), fill(DEEP), fill("#E8F3F3")


def write(ws, cell, value, bold=False, size=10, colour=INK, style=None, centre=False):
    c = ws[cell]
    c.value = value
    c.font = Font(name=FONT, bold=bold, size=size, color=colour.lstrip("#"))
    c.alignment = Alignment(vertical="center", horizontal="center" if centre else None)
    if style:
        c.number_format = style
    return c


def entry(ws, cell, value, style="General"):
    """A cell the user may change."""
    c = write(ws, cell, value, bold=True, colour="#0000FF", style=style, centre=True)
    c.fill, c.border = INPUT, Border(thin, thin, thin, thin)


def result(ws, cell, formula, style="General"):
    write(ws, cell, formula, bold=True, style=style, centre=True).fill = SOFT


def header(ws, row, names, height=34, first_column=1):
    for k, name in enumerate(names, start=first_column):
        c = write(ws, f"{get_column_letter(k)}{row}", name, bold=True, colour="#FFFFFF")
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    ws.row_dimensions[row].height = height


def layout(ws, title, subtitle, sizes):
    ws.sheet_view.showGridLines = False
    for k, width in enumerate(sizes, start=1):
        ws.column_dimensions[get_column_letter(k)].width = width
    write(ws, "A1", title, bold=True, size=16, colour=DEEP)
    write(ws, "A2", subtitle)
    ws.row_dimensions[1].height = 26


def limit(ws, cells, kind, low, high, message):
    """Refuse entries that make no sense."""
    rule = DataValidation(type=kind, operator="between", formula1=str(low), formula2=str(high))
    rule.error, rule.errorTitle, rule.showErrorMessage = message, "Merchant plan", True
    ws.add_data_validation(rule)
    rule.add(cells)


def start_sheet(ws, districts):
    layout(
        ws,
        "Merchant plan",
        "Where to send new salespeople, and what it takes to pay off.",
        [32, 116],
    )
    steps = {
        "1. Say how many people": "On the sheet Plan, in the yellow cells: people, months, new merchants per person and month.",
        "2. Read the list": "People go to the districts with the most payments per merchant first, then to the next ones.",
        "3. Adjust it": "Include the big cities, limit the share of one state, or leave a single district out with No.",
        "4. Check the money": "The sheet Cost shows what one active merchant costs and how long it takes to earn that back.",
        "5. Test before you roll out": "The sheet Pilot holds 90 districts in 45 pairs. A coin has decided which half gets more people.",
    }
    notes = {
        "Merchant": "Any business that has ever signed up in the PhonePe app, from tea stall to supermarket.",
        "Payments per merchant and day": "All payments made with the app in the district (to businesses, to persons, bills), divided by "
        "the merchants registered there. Payments to merchants of other companies are included.",
        SIGN_UP: "10 or more payments per merchant and day.",
        LATER: "5 to 10 payments per merchant and day.",
        WHY: "Fewer than 5. Do merchants use the QR code of another company, or do people pay cash? Ask first.",
        "Limit per district": "At most 10% more merchants than today in one year, on top of the usual growth.",
        "Big cities": "Districts in or around Ahmedabad, Bengaluru, Chennai, Delhi, Hyderabad, Kolkata, Mumbai and Pune.",
        "Data": f"PhonePe Pulse, July to September 2026, {districts} districts with at least 2 lakh users "
        "and 5,000 merchants.",
        "Not in the data": "Which merchants are active in a district. The company knows this and should add it to the list.",
    }
    row = 4
    for title, lines in (("How to use it", steps), ("What the words mean", notes)):
        write(ws, f"A{row}", title, bold=True, size=12, colour=DEEP)
        for row, (name, text) in enumerate(lines.items(), start=row + 1):
            write(ws, f"A{row}", name, bold=True)
            write(ws, f"B{row}", text)
            ws.row_dimensions[row].height = 19
        row += 2
    write(ws, f"A{row}", "Yellow cell").fill = INPUT
    write(ws, f"B{row}", "You fill it in or change it. Everything else is calculated.")


def plan_sheet(ws, plan):
    last = FIRST + len(plan) - 1
    states = 4 + plan["state"].nunique()
    layout(
        ws,
        "Where do the new people go?",
        "Change the yellow cells. Districts with the most payments per merchant are filled first.",
        [8, 27, 24, 12, 18, 9, 12, 13, 12, 12, 10, 13, 10],
    )
    inputs = [
        ("New salespeople", 5_000, "#,##0"),
        ("New merchants per person and month", NEW_MERCHANTS_PER_PERSON_MONTH, "0"),
        ("Months", 12, "0"),
        ("Most new merchants in a district, share of today's", MOST_NEW, "0%"),
        ("Largest share of one state, of the merchants to sign up", 1, "0%"),
        ("Include the big cities?", "No", "@"),
    ]
    for r, (label, value, style) in enumerate(inputs, start=4):
        write(ws, f"A{r}", label)
        entry(ws, f"D{r}", value, style)
    limit(ws, "D4", "whole", 0, 100_000, "Please enter 0 to 100,000 people.")
    limit(ws, "D5", "decimal", 1, 500, "Please enter 1 to 500 merchants per month.")
    limit(
        ws,
        "D6",
        "whole",
        1,
        12,
        "The limit per district is for one year, so please enter 1 to 12 months.",
    )
    limit(ws, "D7", "decimal", 0, 1, "Please enter 0% to 100%.")
    limit(ws, "D8", "decimal", 0.01, 1, "Please enter 1% to 100%.")
    write(ws, "A10", "New merchants to sign up", bold=True)
    result(ws, "D10", "=D4*D5*D6", "#,##0")

    new, level = f"$L${FIRST}:$L${last}", f"$H${FIRST}:$H${last}"
    most = f"$J${FIRST}:$J${last}"
    results = [
        ("New merchants placed", f"=SUM({new})", "#,##0"),
        ("Not placed", "=D10-J4", "#,##0"),
        ("Districts", f'=COUNTIF({new},">0")', "0"),
        ("States", f'=COUNTIF({STATES}!$B$5:$B${states},">0")', "0"),
        ("Payments per merchant and day there", f"=IF(J4=0,0,SUMPRODUCT({new},{level})/J4)", "0.0"),
        (
            "Spread evenly it would be",
            f"=IF(SUM({most})=0,0,SUMPRODUCT({most},{level})/SUM({most}))",
            "0.0",
        ),
    ]
    for r, (label, formula, style) in enumerate(results, start=4):
        write(ws, f"F{r}", label, bold=r in (6, 8))
        result(ws, f"J{r}", formula, style)
    note = (
        "Payments per merchant describe the merchants already there. A new merchant adds far less: "
        "in the past one more merchant went with about 1 to 2 more payments a day in such districts."
    )
    write(ws, "A12", note, size=9, colour=GREY)
    write(
        ws,
        "A13",
        "Big cities: Ahmedabad, Bengaluru, Chennai, Delhi, Hyderabad, Kolkata, Mumbai, Pune and around.",
        size=9,
        colour=GREY,
    )

    names = [
        "Place",
        "District",
        "State",
        "Zone",
        "What to do",
        "Big city",
        "Merchants",
        "Payments per merchant and day",
        "Users per merchant",
        "Most new merchants",
        "Include?",
        "New merchants",
        "People",
    ]
    header(ws, FIRST - 1, names, height=46)
    for r, row in enumerate(plan.itertuples(), start=FIRST):
        above, states_above = f"L${FIRST - 1}:L{r - 1}", f"C${FIRST - 1}:C{r - 1}"
        left = f"$D$10-SUM({above})"
        left_state = f"$D$8*$D$10-SUMIF({states_above},C{r},{above})"
        cells = {
            "A": (row.place, "0"),
            "B": (row.district, None),
            "C": (row.state, None),
            "D": (row.zone, None),
            "E": (row.what_to_do, None),
            "F": (row.city_area, None),
            "G": (int(row.merchants), "#,##0"),
            "H": (row.payments_per_merchant_day, "0.0"),
            "I": (row.users_per_merchant, "0.0"),
            "J": (
                f'=IF(AND(K{r}="Yes",OR(F{r}="No",$D$9="Yes")),INT($D$7*G{r}+0.000001),0)',
                "#,##0;-#,##0;-",
            ),
            "L": (f"=MAX(0,MIN(J{r},{left},{left_state}))", "#,##0;-#,##0;-"),
            "M": (f"=L{r}/($D$5*$D$6)", "#,##0;-#,##0;-"),
        }
        for column, (value, style) in cells.items():
            write(ws, f"{column}{r}", value, style=style, centre=column not in "BCD").border = line
        c = write(ws, f"K{r}", "Yes", colour="#0000FF", centre=True)
        c.fill, c.border = INPUT, line
    choice = DataValidation(type="list", formula1='"Yes,No"', allow_blank=False)
    choice.error, choice.errorTitle, choice.showErrorMessage = "Yes or No", "Merchant plan", True
    ws.add_data_validation(choice)
    choice.add(f"K{FIRST}:K{last}")
    choice.add("D9")

    looks = {SIGN_UP: (TEAL, "FFFFFF"), LATER: (PALE, INK), WHY: (ROSE, "FFFFFF")}
    for text, (back, front) in looks.items():
        style = dict(
            fill=PatternFill("solid", bgColor=back.lstrip("#")),
            font=Font(bold=True, color=front.lstrip("#")),
        )
        rule = FormulaRule(formula=[f'$E{FIRST}="{text}"'], **style)
        ws.conditional_formatting.add(f"E{FIRST}:E{last}", rule)
    chosen = dict(fill=PatternFill("solid", bgColor="E8F3F3"), font=Font(bold=True))
    ws.conditional_formatting.add(
        f"L{FIRST}:M{last}", FormulaRule(formula=[f"$L{FIRST}>0"], **chosen)
    )
    bar = DataBarRule("num", 0, "num", 30, color=PALE.lstrip("#"), showValue=True)
    ws.conditional_formatting.add(f"H{FIRST}:H{last}", bar)
    ws.freeze_panes = f"C{FIRST}"
    ws.auto_filter.ref = f"A{FIRST - 1}:M{last}"
    ws.print_title_rows = f"{FIRST - 1}:{FIRST - 1}"
    return last


def states_sheet(ws, plan, last):
    layout(ws, "People by state", "Follows the sheet Plan.", [36, 16, 12, 12, 16, 16])
    header(
        ws,
        4,
        [
            "State",
            "New merchants",
            "People",
            "Share",
            "Districts on the list",
            "Most new merchants",
        ],
    )
    states = plan.groupby("state")["merchants"].sum().sort_values(ascending=False).index
    area = {c: f"{PLAN}!${c}${FIRST}:${c}${last}" for c in "CJLM"}
    for r, state in enumerate(states, start=5):
        cells = {
            "A": (state, None),
            "B": (f"=SUMIF({area['C']},A{r},{area['L']})", "#,##0;-#,##0;-"),
            "C": (f"=SUMIF({area['C']},A{r},{area['M']})", "#,##0;-#,##0;-"),
            "D": (f"=IF({PLAN}!$J$4=0,0,B{r}/{PLAN}!$J$4)", "0.0%;-0.0%;-"),
            "E": (f"=COUNTIF({area['C']},A{r})", "0"),
            "F": (f"=SUMIF({area['C']},A{r},{area['J']})", "#,##0;-#,##0;-"),
        }
        for column, (value, style) in cells.items():
            write(ws, f"{column}{r}", value, style=style, centre=column != "A").border = line
    end = 4 + len(states)
    write(ws, f"A{end + 1}", "All", bold=True)
    for column, style in zip("BCDEF", ("#,##0", "#,##0", "0.0%", "0", "#,##0")):
        total = f"=SUM({column}5:{column}{end})"
        write(ws, f"{column}{end + 1}", total, bold=True, style=style, centre=True).fill = SOFT
    bar = DataBarRule("num", 0, "max", None, color=PALE.lstrip("#"), showValue=True)
    ws.conditional_formatting.add(f"D5:D{end}", bar)
    ws.freeze_panes = "B5"
    return end


def cost_sheet(ws, registered, active):
    layout(
        ws,
        "What does one active merchant cost?",
        "Change the yellow cells. The notes say where the values come from.",
        [48, 18, 5, 46, 18, 18],
    )
    inputs = [
        (
            "Cost per person and month, ₹",
            COST_PER_PERSON_MONTH,
            "#,##0",
            "Assumption: pay, travel and material",
        ),
        (
            "Share of new merchants that stay active",
            ACTIVE_SHARE,
            "0%",
            "Not known. 21% is the share of all merchants ever registered that were active in September 2026",
        ),
        (
            "Revenue per active merchant and month, ₹",
            REVENUE_PER_ACTIVE_MONTH,
            "#,##0",
            "All merchant revenue / active merchants, not profit. A small shop brings less, try 100",
        ),
    ]
    header(ws, 4, ["Input", "Value"], 20)
    for r, (label, value, style, note) in enumerate(inputs, start=5):
        write(ws, f"A{r}", label)
        entry(ws, f"B{r}", value, style)
        write(ws, f"D{r}", note, size=9, colour=GREY)
    limit(ws, "B5", "decimal", 1, 1_000_000, "Please enter the cost in rupees.")
    limit(ws, "B6", "decimal", 0.01, 1, "Please enter 1% to 100%.")
    limit(ws, "B7", "decimal", 1, 100_000, "Please enter the revenue in rupees.")

    header(ws, 10, ["Result", "Value"], 20)
    results = [
        ("Cost per new merchant, ₹", f"=B5/{PLAN}!D5", "#,##0"),
        ("Cost per active merchant, ₹", "=B11/B6", "#,##0"),
        ("Months until an active merchant has earned that back", "=B12/B7", "0.0"),
        ("Share that must stay active to earn it back in 12 months", "=B11/(12*B7)", "0%"),
        ("Cost of the people with work, ₹ crore", f"={PLAN}!J4/{PLAN}!D5*B5/10000000", "#,##0.0"),
        ("Active merchants from the plan", f"={PLAN}!J4*B6", "#,##0"),
    ]
    for r, (label, formula, style) in enumerate(results, start=11):
        write(ws, f"A{r}", label, bold=r in (12, 13))
        result(ws, f"B{r}", formula, style)

    header(
        ws,
        10,
        ["Share that stays active", "Cost per active merchant, ₹", "Months to earn back"],
        32,
        4,
    )
    for r, share in enumerate((0.1, 0.2, 0.3, 0.4, 0.5, 0.6), start=11):
        entry(ws, f"D{r}", share, "0%")
        write(ws, f"E{r}", f"=$B$11/D{r}", style="#,##0", centre=True).border = line
        write(ws, f"F{r}", f"=E{r}/$B$7", style="0.0", centre=True).border = line

    write(
        ws,
        "A19",
        "Sign up new merchants or bring back inactive ones?",
        bold=True,
        size=12,
        colour=DEEP,
    )
    lines = [
        ("Registered merchants, September 2026, million", registered, "0.0"),
        ("Active in a month, million", active, "0.0"),
        ("Not active, million (some have closed)", "=B20-B21", "0.0"),
    ]
    for r, (label, value, style) in enumerate(lines, start=20):
        write(ws, f"A{r}", label)
        write(ws, f"B{r}", value, style=style, centre=True)
    write(ws, "A23", "More active merchants wanted, million")
    entry(ws, "B23", 1, "0.0")
    limit(ws, "B23", "decimal", 0.1, 40, "Please enter 0.1 to 40 million.")
    write(ws, "A24", "New merchants to sign up for that, million")
    result(ws, "B24", "=B23/B6", "0.0")
    write(ws, "A25", "Or: share of the inactive merchants to bring back")
    result(ws, "B25", "=B23/B22", "0.0%")
    note = "Not in the cost: devices, service, and merchants who leave again."
    write(ws, "A26", note, size=9, colour=GREY)


def pilot_sheet(ws, districts, chance):
    layout(
        ws,
        "Pilot: 90 districts, 45 pairs, three groups",
        "Both districts of a pair grew at a similar speed last year. A coin decided which one gets more people. The other one gets none.",
        [8, 18, 15, 28, 20, 13, 16, 10, 4, 28, 13, 13, 13],
    )
    names = [
        "Pair",
        "What to do",
        "Group",
        "District",
        "State",
        "Merchants",
        "Merchant growth last year",
        "People",
    ]
    header(ws, 4, names, 34)
    for r, row in enumerate(districts.itertuples(), start=5):
        values = [
            (row.pair, "0"),
            (row.what_to_do, None),
            (row.group, None),
            (row.district, None),
            (row.state, None),
            (int(row.merchants), "#,##0"),
            (row.merchants_growth_last_year, "0.0%"),
            (int(row.people), "0;-0;-"),
        ]
        for k, (value, style) in enumerate(values, start=1):
            cell = f"{get_column_letter(k)}{r}"
            write(ws, cell, value, style=style, centre=k not in (4, 5)).border = line
    end = 4 + len(districts)
    style = dict(
        fill=PatternFill("solid", bgColor="E8F3F3"), font=Font(bold=True, color=DEEP.lstrip("#"))
    )
    ws.conditional_formatting.add(f"A5:H{end}", FormulaRule(formula=['$C5="More people"'], **style))
    write(ws, f"A{end + 1}", "All", bold=True, centre=True)
    result(ws, f"F{end + 1}", f"=SUM(F5:F{end})", "#,##0")
    result(ws, f"H{end + 1}", f"=SUM(H5:H{end})", "0")

    write(
        ws,
        "J2",
        "Pilots out of 100 that notice the change after one year, per group",
        bold=True,
        colour=DEEP,
    )
    sizes = {"K": 10, "L": 15, "M": 20}
    header(ws, 4, ["Real change", *(f"{2 * n} districts" for n in sizes.values())], 34, 10)
    rows = [("merchants", 3), ("merchants", 5), ("payments", 1), ("payments", 3), ("payments", 5)]
    table = chance.groupby(["what", "real_change_percent", "pairs"])["noticed"].mean()
    for r, (what, change) in enumerate(rows, start=5):
        write(ws, f"J{r}", f"{change}% more {what}").border = line
        for column, pairs in sizes.items():
            value = 100 * table[what, change, pairs]
            write(ws, f"{column}{r}", round(value), style="0", centre=True).border = line
    rules = [
        "How to judge the pilot",
        "1. Did the districts with more people get clearly more new merchants, beyond chance?",
        "2. How many new merchants were active in month 3, 6 and 12?",
        "3. In which of the three groups did one person bring the most active merchants?",
        "Active: at least 5 payments from 3 different payers in the month.",
        "Payments of a whole district are too noisy to judge the pilot.",
        "People: enough for 5% more merchants than usual.",
    ]
    for r, text in enumerate(rules, start=12):
        write(ws, f"J{r}", text, bold=r == 12)
    ws.freeze_panes = "A5"


def checks_sheet(ws, plan, last, states_end):
    layout(ws, "Checks", "The workbook tests itself. Every line should say OK.", [72, 18, 18, 14])
    header(ws, 4, ["Check", "Value", "Expected", "Result"], 22)
    area = {c: f"{PLAN}!${c}${FIRST}:${c}${last}" for c in "AFGJL"}
    largest = f"MAX({STATES}!D5:D{states_end})"
    rows = [
        ("Merchants on the list are complete", f"=SUM({area['G']})", int(plan["merchants"].sum())),
        ("Every place is used once", f"=SUM({area['A']})", len(plan) * (len(plan) + 1) // 2),
        (
            "Districts are sorted by payments per merchant",
            f"=SUMPRODUCT(--({PLAN}!H{FIRST}:H{last - 1}<{PLAN}!H{FIRST + 1}:H{last}))",
            0,
        ),
        ("No district is above its limit", f"=SUMPRODUCT(--({area['L']}>{area['J']}))", 0),
        ("States add up to the plan", f"={STATES}!B{states_end + 1}", f"={PLAN}!J4"),
        ("Placed and not placed add up to the target", f"={PLAN}!J4+{PLAN}!J5", f"={PLAN}!D10"),
        (
            "No state is above its limit",
            f"=IF({largest}*{PLAN}!J4<={PLAN}!D8*{PLAN}!D10+0.001,1,0)",
            1,
        ),
        (
            "Big cities are left out when they should be",
            f'=IF({PLAN}!D9="Yes",0,SUMIF({area["F"]},"Yes",{area["L"]}))',
            0,
        ),
    ]
    for r, (name, value, expected) in enumerate(rows, start=5):
        verdict = f'=IF(ABS(B{r}-C{r})<0.001,"OK","Look here")'
        write(ws, f"A{r}", name)
        write(ws, f"B{r}", value, style="#,##0", centre=True)
        write(ws, f"C{r}", expected, style="#,##0", centre=True)
        write(ws, f"D{r}", verdict, bold=True, centre=True)
        for column in "ABCD":
            ws[f"{column}{r}"].border = line
    style = dict(
        fill=PatternFill("solid", bgColor=ROSE.lstrip("#")), font=Font(bold=True, color="FFFFFF")
    )
    end = 4 + len(rows)
    ws.conditional_formatting.add(f"D5:D{end}", FormulaRule(formula=['$D5<>"OK"'], **style))


if __name__ == "__main__":
    plan = pd.read_csv(OUTPUTS / "district_plan.csv")
    active = pd.read_csv(OUTPUTS / "registered_and_active.csv").iloc[-1]
    book = Workbook()
    start = book.active
    start.title = "Start"
    start_sheet(start, len(plan))
    last = plan_sheet(book.create_sheet(PLAN), plan)
    states_end = states_sheet(book.create_sheet(STATES), plan, last)
    cost_sheet(
        book.create_sheet(COST), active["registered_million"], active["monthly_active_million"]
    )
    pilot_sheet(
        book.create_sheet("Pilot"),
        pd.read_csv(OUTPUTS / "pilot_districts.csv"),
        pd.read_csv(OUTPUTS / "pilot_chance.csv"),
    )
    checks_sheet(book.create_sheet("Checks"), plan, last, states_end)
    for sheet, colour in zip(book, (DEEP, TEAL, PALE, ROSE, PALE, GREY)):
        sheet.sheet_properties.tabColor = colour.lstrip("#")
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToHeight = 0 if sheet.title in (PLAN, "Pilot") else 1
        sheet.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        sheet.sheet_view.tabSelected = sheet.title == PLAN
    book.active = 1
    book.properties.creator = book.properties.lastModifiedBy = "Likhitha Sri Aparna Bethineedi"
    book.properties.title = "Merchant plan"
    path = ROOT / "excel" / "merchant_plan.xlsx"
    path.parent.mkdir(exist_ok=True)
    book.save(path)
    print("saved", path.name)
