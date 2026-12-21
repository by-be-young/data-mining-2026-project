"""复核逐样本预测并生成报告用矢量图。"""
import json
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn import metrics
from run import DATA, TASK

out = TASK / "results" / sys.argv[1]
scores = json.loads((out / "metrics.json").read_text(encoding="utf8"))["metrics"]
df = pd.read_csv(out / "predictions.csv")
folder = TASK.parents[1] / "report/figures/task4"
folder.mkdir(exist_ok=True, parents=True)
blue, red = "#136784", "#cf5628"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(2, 2, figsize=(8, 4.6), layout="constrained")
a, b, c, d = axes.flat

for key, row in scores["models"].items():
    pred = df[key] > row["threshold"]
    assert np.array_equal(metrics.confusion_matrix(df.label, pred), row["confusion_matrix"])
    assert np.isclose(metrics.roc_auc_score(df.label, df[key]), row["auroc"])
    assert np.isclose(metrics.average_precision_score(df.label, df[key]), row["auprc"])
    assert np.isclose(metrics.f1_score(df.label, pred), row["f1"])
assert np.array_equal(df.pred, df.score > scores["threshold"])
for lab, color, name in [(0, blue, "Normal"), (1, red, "Positive")]:
    a.hist(np.log10(df.score[df.label == lab]), bins=32, color=color, alpha=.75, label=name)
a.axvline(np.log10(scores["threshold"]), color="black", ls="--")
a.set(xlabel="log10 anomaly score", ylabel="Count", yscale="log")
a.legend(frameon=False, fontsize=8)
for key, color in [("RobustKDE", blue), ("Mahalanobis", red), ("PCA", "0.5")]:
    fpr, tpr, _ = metrics.roc_curve(df.label, df[key])
    precision, recall, _ = metrics.precision_recall_curve(df.label, df[key])
    b.plot(fpr, tpr, label=key, color=color)
    c.plot(recall, precision, color=color)
b.legend(frameon=False, fontsize=8, loc="lower right")
b.set(xlabel="False positive rate", ylabel="True positive rate")
c.set(xlabel="Recall", ylabel="Precision")
c.axhline(df.label.mean(), color="0.6", ls="--")
for subset, color in [("train", blue), ("test", red)]:
    x = pd.read_csv(DATA / f"thyroid/{subset}-set.csv", usecols=["feature_2"]).feature_2
    d.ecdf(x, label=subset, color=color)
d.set(xscale="symlog", xlabel="Feature 2 (symmetric log scale)", ylabel="Empirical CDF")
d.legend(frameon=False, fontsize=8)
fig.savefig(folder / "evaluation.pdf", dpi=220,
            metadata={"Creator": None, "Producer": None, "CreationDate": None})
