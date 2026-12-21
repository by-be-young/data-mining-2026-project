"""用连续的十二次气象观测预测下一时刻 CO₂。"""
import json
import os
import platform
import subprocess
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from threadpoolctl import threadpool_limits

TASK = Path(__file__).resolve().parents[1]
DATA = Path(os.getenv("DM_DATA_ROOT", TASK.parents[1] / "data/raw/DM_2026_Dataset"))


def save(out, name, obj):
    """保留完整精度，便于从预测文件独立复算。"""
    (out / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


def run():
    """每次运行创建新目录，先冻结配置，再执行最终评估。"""
    start = time.perf_counter()
    now = datetime.now().astimezone()
    exp = now.strftime("%Y%m%d-%H%M_") + TASK.name[6:]
    out = TASK / "results" / exp
    out.mkdir(parents=True)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=TASK, text=True).strip()
    with threadpool_limits(1):
        config, metrics, frame = experiment(out)
    frame.to_csv(out / "predictions.csv", index=False)
    elapsed = round(time.perf_counter() - start, 3)
    result = dict(task=TASK.name, exp_id=exp, git_commit=commit, created_at=now.isoformat(),
                  seed=config["seed"], data=config["split"], config=config, metrics=metrics,
                  runtime_sec=elapsed, notes="CPU, single thread")
    save(out, "metrics.json", result)
    log = (f"python tasks/{TASK.name}/src/run.py\nCPU {platform.machine()} Python {platform.python_version()} "
           f"numpy {np.__version__} pandas {pd.__version__} sklearn {sklearn.__version__}\n"
           f"{exp} {commit} {elapsed}s\n")
    (out / "run.log").write_text(log, encoding="utf8")
    print(log, metrics["primary"], metrics["models"][metrics["primary"]])


from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


def windows():
    """按目标时刻分段，共享边界前已观测的历史，跳过缺测和不等间距窗口。"""
    raw = pd.read_csv(DATA / "weather.csv", parse_dates=["date"])
    assert raw.shape == (26200, 22)
    df = raw.drop_duplicates("date").set_index("date")
    assert df.index.is_monotonic_increasing and df.columns[-1] == "CO2 (ppm)"
    a = df.to_numpy(float)
    a[a <= -999] = np.nan
    first, second = int(len(a)*.70), int(len(a)*.85)
    z = StandardScaler().fit(a[:first]).transform(a)
    t = np.arange(12, len(a))
    good = df.index[t] - df.index[t-12] == pd.Timedelta(hours=2)
    idx = t[:, None] + np.arange(-12, 0)
    good &= np.isfinite(z[idx]).all(axis=(1, 2)) & np.isfinite(a[t, -1])
    t, idx = t[good], idx[good]
    bounds = np.searchsorted(t, [first, second])
    split = dict(val_start=str(df.index[first]), test_start=str(df.index[second]),
                 counts=np.diff([0, *bounds, len(t)]).tolist(), raw=len(raw),
                 missing=np.isnan(a).sum(axis=0).tolist(), duplicates=len(raw)-len(df),
                 gaps=int((df.index.diff() > pd.Timedelta(minutes=10)).sum()))
    return z[idx], a[t-1, -1], a[t, -1], df.index[t], split


def cnn(x, target, seed):
    """宽度为 3 的共享卷积核接 ReLU 和线性读出，用小批量梯度下降学习增量。"""
    rng = np.random.default_rng(seed)
    patches = np.lib.stride_tricks.sliding_window_view(x, 3, axis=1).reshape(len(x), 10, 63)
    kernels = rng.normal(0, .08, (63, 8))
    weights = rng.normal(0, .01, 80)
    for _ in range(8):
        for batch in np.array_split(rng.permutation(len(target)), 100):
            p = patches[batch].reshape(-1, 63)
            h = np.maximum(p @ kernels, 0).reshape(len(batch), -1)
            # Huber 损失的导数在大幅跳变时截断，减小尖峰对更新的影响。
            grad = np.clip(h @ weights - target[batch], -2, 2) / len(batch)
            back = grad[:, None] * weights * (h > 0)
            kernels -= .01 * (p.T @ back.reshape(-1, 8))
            weights -= .01 * (h.T @ grad)
    return np.maximum(patches @ kernels, 0).reshape(len(x), -1) @ weights


def evaluate(y, pred):
    """所有误差均在原始 ppm 尺度计算。"""
    return dict(rmse=root_mean_squared_error(y, pred), mae=mean_absolute_error(y, pred),
                r2=r2_score(y, pred))


def experiment(out):
    """只用验证集 RMSE 确定主模型，保留每个随机种子的对照。"""
    x, last, y, dates, split = windows()
    n, v, test = split["counts"]
    b = n + v
    flat = x.reshape(len(x), -1)
    delta = y[:n] - last[:n]
    seeds = [42, 43, 44]
    pred = {"Persistence": last, "Ridge": Ridge(alpha=100).fit(flat[:n], y[:n]).predict(flat)}
    tree = HistGradientBoostingRegressor(max_iter=80, max_leaf_nodes=12, early_stopping=False,
                                         min_samples_leaf=50, random_state=42)
    pred["Boost"] = last + tree.fit(flat[:n], delta).predict(flat)
    for s in seeds:
        mlp = MLPRegressor(hidden_layer_sizes=(32,), max_iter=35, random_state=s, shuffle=False, alpha=.1)
        pred[f"MLP{s}"] = last + mlp.fit(flat[:n], delta).predict(flat)
        pred[f"CNN{s}"] = last + cnn(x, delta, s)
    for name in ["MLP", "CNN"]:
        pred[name] = np.mean([pred[f"{name}{s}"] for s in seeds], axis=0)
    # 比较直接预测浓度和在相同窗口上学习变化量。
    pred["Delta"] = last + Ridge(alpha=100).fit(flat[:n], delta).predict(flat)
    pred["Blend"] = (pred["Delta"] + pred["Boost"] + pred["CNN"]) / 3
    val = {k: evaluate(y[n:b], p[n:b]) for k, p in pred.items()}
    candidates = ["Persistence", "Ridge", "Boost", "MLP", "CNN", "Delta", "Blend"]
    primary = min(candidates, key=lambda k: val[k]["rmse"])
    config = dict(seed=seeds, split=split, primary=primary, validation=val,
                  cleaning="keep first timestamp, reject gaps and <=-999; train-only z-score",
                  # mlp 各项超参对三个种子相同，random_state 记的是循环最后一个种子，全部种子见 seed。
                  window=[12, 21], ridge_alpha=100, boost=tree.get_params(), mlp=mlp.get_params(),
                  cnn="3x21x8 ReLU, SGD lr=.01, 100 batches x 8 epochs, Huber 2",
                  blend="mean(Delta,Boost,CNN)")
    save(out, "config.json", config)
    models = {k: evaluate(y[b:], p[b:]) for k, p in pred.items()}
    stats = {}
    for name in ["MLP", "CNN"]:
        scores = pd.DataFrame([models[f"{name}{s}"] for s in seeds])
        stats[name] = dict(mean=scores.mean().to_dict(), std=scores.std(ddof=0).to_dict())
    frame = pd.DataFrame(dict(timestamp=dates[b:], y_true=y[b:], y_pred=pred[primary][b:],
                              **{k: p[b:] for k, p in pred.items()}))
    jump = np.abs(y[b:] - last[b:]) >= 5
    groups = {k: dict(count=int(m.sum()), **evaluate(y[b:][m], pred[primary][b:][m]))
              for k, m in [("jump", jump), ("stable", ~jump)]}
    return config, dict(primary=primary, models=models, seed_stats=stats, groups=groups,
                        n_test=test, split=split, **models[primary]), frame


if __name__ == "__main__":
    run()
