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
folder = TASK.parents[1] / "report/figures/task3"
folder.mkdir(exist_ok=True, parents=True)
blue, red = "#136784", "#cf5628"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(2, 2, figsize=(8, 4.6), layout="constrained")
a, b, c, d = axes.flat

for key, row in scores["models"].items():
    error = df[key] - df.y_true
    assert np.isclose(np.sqrt(np.mean(error**2)), row["rmse"])
    assert np.isclose(abs(error).mean(), row["mae"])
    assert np.isclose(metrics.r2_score(df.y_true, df[key]), row["r2"])
assert np.allclose(df.y_pred, df[scores["primary"]])
for key, name, color in [("y_true", "Observed", blue), ("y_pred", "Forecast", red)]:
    a.plot(np.arange(288)/6, df[key][:288], label=name, color=color, lw=1)
a.set(xlabel="Hours from test start", ylabel="CO2 (ppm)")
a.legend(frameon=False, fontsize=8)
err = df.y_pred - df.y_true
b.hist(err, bins=60, color=blue)
b.set(xlabel="Forecast minus observed (ppm)", ylabel="Count", yscale="log")
names = ["Persistence", "Ridge", "MLP", "CNN", "Delta", "Blend", "Boost"]
c.scatter([scores["models"][k]["rmse"] for k in names], names, color=[blue]*6+[red])
c.grid(axis="x", alpha=.3)
c.set_xlabel("Test RMSE (ppm)")
d.scatter(df.y_pred, err, s=2, alpha=.35, color=blue, rasterized=True)
d.axhline(0, color=red, lw=1)
d.set(xlabel="Forecast (ppm)", ylabel="Residual (ppm)")
fig.savefig(folder / "evaluation.pdf", dpi=220,
            metadata={"Creator": None, "Producer": None, "CreationDate": None})
