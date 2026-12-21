"""仅用正常样本拟合并校准甲状腺异常检测模型。"""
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


from sklearn.covariance import EmpiricalCovariance
from sklearn.decomposition import PCA
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.neighbors import KernelDensity, LocalOutlierFactor
from sklearn.preprocessing import RobustScaler, StandardScaler
from sklearn.svm import OneClassSVM


def fit_models(train):
    """统一分数方向为越高越异常。KDE 的两种尺度仅改变缩放方式。"""
    scaler = StandardScaler().fit(train)
    z = scaler.transform(train)
    robust = RobustScaler().fit(train)
    cov = EmpiricalCovariance().fit(z)
    svm = OneClassSVM(nu=.025).fit(z)
    lof = LocalOutlierFactor(n_neighbors=25, novelty=True).fit(z)
    kde = KernelDensity(bandwidth=.5).fit(z)
    pca = PCA(n_components=4, svd_solver="full").fit(z)
    local = KernelDensity(bandwidth=.5).fit(robust.transform(train))

    def score(x):
        """按同一行顺序输出各方法的异常度。"""
        a = scaler.transform(x)
        residual = a - pca.inverse_transform(pca.transform(a))
        return pd.DataFrame(dict(Mahalanobis=cov.mahalanobis(a), SVM=-svm.score_samples(a),
                                 LOF=-lof.score_samples(a), KDE=-kde.score_samples(a),
                                 PCA=np.sum(residual**2, axis=1),
                                 RobustKDE=-local.score_samples(robust.transform(x))))
    return score


def evaluate(y, score, threshold):
    """测试标签只进入最终评估，混淆矩阵先正常后患病。"""
    pred = score > threshold
    return dict(auroc=roc_auc_score(y, score), auprc=average_precision_score(y, score),
                precision=precision_score(y, pred, zero_division=0), recall=recall_score(y, pred),
                f1=f1_score(y, pred), accuracy=accuracy_score(y, pred),
                confusion_matrix=confusion_matrix(y, pred).tolist(), threshold=threshold)


def experiment(out):
    """在独立正常校准集估计右尾阈值，预先指定鲁棒核密度为主模型。"""
    root = DATA / "thyroid"
    train = pd.read_csv(root / "train-set.csv")
    assert train.shape == (1839, 6) and "label" not in train
    order = np.random.default_rng(42).permutation(len(train))
    score = fit_models(train.iloc[order[:1471]])
    calibration = score(train.iloc[order[1471:]])
    thresholds = calibration.quantile(.975, interpolation="higher").to_dict()
    primary = "RobustKDE"
    rule = "score > calibration quantile 0.975 (higher)"
    split = dict(n_fit=1471, n_calibration=368, n_test=1933, permutation="numpy default_rng(42)")
    config = dict(seed=42, primary=primary, split=split, thresholds=thresholds, threshold_rule=rule,
                  scaler="StandardScaler except RobustKDE median/IQR", svm_nu=.025,
                  svm_gamma="scale", lof_neighbors=25, kde_bandwidth=.5, pca_components=4,
                  covariance="empirical")
    save(out, "config.json", config)
    path = root / "test-set.csv"
    features = pd.read_csv(path, usecols=train.columns)[train.columns]
    assert features.shape == (1933, 6)
    scores = score(features)
    pred = (scores[primary] > thresholds[primary]).astype(int)
    y = pd.read_csv(path, usecols=["label"]).label.astype(int)
    models = {k: evaluate(y, scores[k], thresholds[k]) for k in scores}
    frame = pd.DataFrame(dict(row_id=y.index, score=scores[primary], pred=pred, label=y))
    # 保留官方测试集，另算剔除跨集合重复记录后的敏感性结果。
    dup = pd.MultiIndex.from_frame(features).isin(pd.MultiIndex.from_frame(train))
    audit = dict(duplicates=int(dup.sum()), duplicated_cases=int(y[dup].sum()),
                 prevalence=y.mean(), train_max=train.feature_2.max(), test_max=features.feature_2.max(),
                 train_std=train.std().to_dict(), unique_test=evaluate(
                     y[~dup], scores[primary][~dup], thresholds[primary]))
    return config, dict(primary=primary, models=models, split=split, threshold_rule=rule,
                        audit=audit, **models[primary]), frame.join(scores)


if __name__ == "__main__":
    run()
