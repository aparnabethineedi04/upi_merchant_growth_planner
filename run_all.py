"""Run the whole project in order. Takes less than a minute on a normal laptop."""

import subprocess
import sys
import time
from pathlib import Path

STEPS = [
    "step1_load_data",
    "step2_check_data",
    "step3_market",
    "step4_demand",
    "step5_does_it_pay",
    "step6_test_the_lists",
    "step7_pilot_size",
    "step8_plan",
    "step9_report_tables",
    "step10_run_sql",
    "step11_charts",
    "step12_excel_tool",
]

if __name__ == "__main__":
    source = Path(__file__).parent / "src"
    for name in STEPS:
        start = time.time()
        print(f"\n===== {name} =====", flush=True)
        subprocess.run([sys.executable, str(source / f"{name}.py")], check=True)
        print(f"done in {time.time() - start:.0f} seconds", flush=True)
