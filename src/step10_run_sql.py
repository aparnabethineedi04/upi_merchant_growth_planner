"""Step 10. Run every question in sql/business_questions.sql and save the answers."""

import re

import duckdb

from config import DATA, OUTPUTS, ROOT

VIEWS = {
    "districts": DATA / "district_quarter.csv",
    "states": DATA / "state_quarter.csv",
    "plan": OUTPUTS / "district_plan.csv",
    "active": OUTPUTS / "registered_and_active.csv",
}

if __name__ == "__main__":
    folder = OUTPUTS / "sql"
    folder.mkdir(exist_ok=True)
    con = duckdb.connect()
    for name, path in VIEWS.items():
        con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_csv('{path}')")
    text = (ROOT / "sql" / "business_questions.sql").read_text(encoding="utf-8")
    for number, title, query in re.findall(r"-- (Q\d\d) \| (.+?)\n(.+?;)\n", text, flags=re.S):
        answer = con.execute(query).df()
        answer.to_csv(folder / f"{number.lower()}.csv", index=False)
        print(f"\n{number}  {title}\n{answer.to_string(index=False)}")
