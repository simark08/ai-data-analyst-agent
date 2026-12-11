import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def make_chart(result, title, filename="chart.png"):
    if result is None or len(result) < 2 or len(result.columns) < 2:
        return None

    labels = result.iloc[:, 0].astype(str).tolist()[:10]
    values = pd.to_numeric(result.iloc[:, 1], errors="coerce").tolist()[:10]
    if all(pd.isna(v) for v in values):
        return None

    plt.figure(figsize=(8, 4.5))
    plt.barh(labels[::-1], values[::-1])
    plt.title(title, fontsize=11)
    plt.xlabel(result.columns[1])
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
    return filename