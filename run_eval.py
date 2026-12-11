import time

import pandas as pd

from agent import ask
from db import run_query
from eval_set import EVAL_SET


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
    if column_values(gold, 0) != column_values(answer, 0):
        return False
    if gold.shape[1] > 1 and answer.shape[1] > 1:
        return column_values(gold, 1) == column_values(answer, 1)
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
report.to_csv("eval_results.csv", index=False)
score = int(report["passed"].sum())
print(f"\nAccuracy: {score}/{len(report)} = {score / len(report) * 100:.0f}%")