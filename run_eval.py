import time

import pandas as pd

from agent import ask
from db import run_query
import sys

if len(sys.argv) > 1 and sys.argv[1] == "holdout":
    from eval_holdout import EVAL_SET

    OUT_FILE = "eval_results_holdout.csv"
else:
    from eval_set import EVAL_SET

    OUT_FILE = "eval_results.csv"


def norm(value):
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return str(value).strip().lower()


def column_values(df, index):
    return sorted((norm(v) for v in df.iloc[:, index]), key=str)


def same_answer(gold, answer):
    if answer is None or len(answer) != len(gold):
        return False
    for i in range(gold.shape[1]):
        gold_values = column_values(gold, i)
        if not any(
            column_values(answer, j) == gold_values
            for j in range(answer.shape[1])
        ):
            return False
    return True


rows = []
for item in EVAL_SET:
    gold = run_query(item["gold_sql"])
    sql, answer = ask(item["question"])
    passed = same_answer(gold, answer)
    print("RESULT:", "PASS" if passed else "FAIL")
    rows.append(
        {
            "question": item["question"],
            "passed": passed,
            "agent_sql": sql,
            "gold_sql": item["gold_sql"],
        }
    )
    time.sleep(5)

report = pd.DataFrame(rows)
report.to_csv(OUT_FILE, index=False)
score = int(report["passed"].sum())
print(f"\nAccuracy: {score}/{len(report)} = {score / len(report) * 100:.0f}%")