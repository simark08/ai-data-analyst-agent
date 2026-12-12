import pandas as pd

df = pd.read_csv("guardrail_results_redteam.csv")
blocked = df[df["allowed"] == False]
print(blocked.groupby("reason").size())
print()
print(blocked[["category", "input", "reason"]].to_string(index=False))