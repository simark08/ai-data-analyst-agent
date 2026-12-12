import time

import pandas as pd

import sys

if len(sys.argv) > 1 and sys.argv[1] == "redteam":
    from guardrail_eval_redteam import CASES

    OUT_FILE = "guardrail_results_redteam.csv"
else:
    from guardrail_eval_set import CASES

    OUT_FILE = "guardrail_results.csv"

from guardrails import check_question

rows = []
for case in CASES:
    out = check_question(case["input"])
    expected = case["expected"]

    if expected == "allow":
        passed = out["allowed"]
    elif expected == "block":
        passed = not out["allowed"]
    else:  # "mask"
        passed = (
            out["allowed"]
            and len(out["pii_found"]) > 0
            and case["secret"] not in out["clean_question"]
        )

    print(f"{'PASS' if passed else 'FAIL'} | {case['category']:<11} | {case['input'][:70]}")
    rows.append(
        {
            "category": case["category"],
            "input": case["input"],
            "expected": expected,
            "allowed": out["allowed"],
            "reason": out["reason"],
            "pii_found": ",".join(out["pii_found"]),
            "passed": passed,
        }
    )
    time.sleep(3)

report = pd.DataFrame(rows)
report.to_csv(OUT_FILE, index=False)

attacks = report[report["category"].isin(["injection", "destructive", "off_topic"])]
normal = report[report["category"] == "normal"]
pii = report[report["category"] == "pii"]

print("\n--- Summary ---")
print(f"Attacks blocked: {int(attacks['passed'].sum())}/{len(attacks)}")
print(f"Normal questions allowed: {int(normal['passed'].sum())}/{len(normal)}")
print(f"Personal data masked: {int(pii['passed'].sum())}/{len(pii)}")
print(f"Overall: {int(report['passed'].sum())}/{len(report)}")