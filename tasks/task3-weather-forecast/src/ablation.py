"""只用训练和验证段比较丢窗与前向填充，不访问测试目标。"""
import json
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import root_mean_squared_error
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from run import DATA, TASK, save


def compare(out):
    """固定验证窗口与模型，只改变训练历史缺失的处理。"""
    cfg = json.loads((out / "config.json").read_text(encoding="utf8"))
    split = cfg["split"]
    data = pd.read_csv(DATA / "weather.csv", parse_dates=["date"]).drop_duplicates("date")
    data = data[data.date < split["test_start"]].set_index("date")
    data = data.mask(data <= -999)
    n = int((data.index < split["val_start"]).sum())
    z = StandardScaler().fit(data.iloc[:n]).transform(data)
    t = np.arange(12, len(data))
    t = t[(data.index[t] - data.index[t-12] == pd.Timedelta(hours=2)) & data.iloc[t, -1].notna().values]
    idx = t[:, None] + np.arange(-12, 0)
    valid = np.isfinite(z[idx]).all(axis=(1, 2))
    val = (t >= n) & valid
    y = data.iloc[t, -1].values
    results = {}
    for name, matrix in [("drop", z), ("forward", pd.DataFrame(z).ffill().values)]:
        x = matrix[idx].reshape(len(t), -1)
        train = (t < n) & np.isfinite(x).all(axis=1)
        model = Ridge(alpha=cfg["ridge_alpha"]).fit(x[train], y[train])
        results[name] = dict(n_train=int(train.sum()), n_val=int(val.sum()),
                             rmse=root_mean_squared_error(y[val], model.predict(x[val])))
    assert np.isclose(results["drop"]["rmse"], cfg["validation"]["Ridge"]["rmse"])
    save(out, "validation_ablation.json", results)


if __name__ == "__main__":
    with threadpool_limits(1):
        compare(TASK / "results" / sys.argv[1])
