# 任务 2：图像异常检测（hazelnut / zipper）

| 项 | 内容 |
|---|---|
| Owner | 吴昌骏（@by-be-young） |
| 分支 | `task2-image-anomaly` |
| 上下文包 | [`docs/tasks/task2-image-anomaly.md`](../../docs/tasks/task2-image-anomaly.md) |
| 数据 | `data/raw/DM_2026_Dataset/Image_Anomaly_Detection/`（hazelnut、zipper，共 602 张） |
| 状态 | IN_PROGRESS（E0–E4 全量实验运行中，见 [`docs/status.md`](../../docs/status.md)） |

> 本 README 先落环境与运行方式，实验日志、结果速览与 `report_assets/summary.md` 在全量干净重跑完成后补齐。

## 环境与运行

### 1. 环境安装

Python 3.11+（已在 **Python 3.13.16 / Windows 11 / 纯 CPU** 验证；CPU 即可跑完全部配置，无需 GPU）。在 `tasks/task2-image-anomaly/` 下：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` 锁定：numpy 2.5.5、scipy 1.18.1、scikit-learn 1.10.0、scikit-image 0.26.0、pillow 13.0.0、opencv-python-headless 5.1.0.95、matplotlib 3.11.2、pandas 3.1.2、PyYAML 6.0.5、tqdm 4.70.2、torch 2.16.0（CPU）、torchvision 0.29.2、timm 1.0.32、huggingface_hub 2.8.0、safetensors 0.8.0。

> 深度特征权重（ResNet-50 / ConvNeXt-Tiny / ViT-B/16 / CLIP ViT-B/16 / DINOv2 ViT-S/14 / DINOv2 ViT-B/14）由 timm 从 Hugging Face Hub 自动下载（首次运行需联网；如访问受限可设 `$env:HF_ENDPOINT="https://hf-mirror.com"`）。预训练权重只作冻结特征提取器；E3 的 ResNet-18 微调只在 450 张训练集（含验证切分）上训练，**测试集 102 张只在最终评估时打分**。

### 2. 数据前置

- `DM_DATA_ROOT`（缺省 `<repo>/data/raw/DM_2026_Dataset`，可用环境变量覆盖）下需存在：
  - `Image_Anomaly_Detection/hazelnut/{train/good/001.png..200.png, train/bad/001.png..050.png, test/001.png..055.png}`
  - `Image_Anomaly_Detection/zipper/{train/good/001.png..200.png, train/bad/001.png..050.png, test/001.png..047.png}`
  - `Image_Anomaly_Detection/image_anomaly_labels.json`（102 条测试标签，**只在最终评估阶段读取**）
- 解压方式：把 `DM_2026_Dataset/Image_Anomaly_Detection.zip` 解压到 `data/raw/DM_2026_Dataset/Image_Anomaly_Detection/`。
- 核对数据事实（应输出 602 张、hazelnut 200 good + 50 bad + 55 test、zipper 200 good + 50 bad + 47 test，测试标签 102 条：hazelnut 40/15、zipper 32/15）：

```powershell
.\.venv\Scripts\python.exe -c "from src import data; import json; print(json.dumps(data.verify_dataset(), ensure_ascii=False, indent=1))"
```

- 派生缓存（均为可重算的 gitignored 数据）：`data/processed/task2/images/rgb_224.npy`、`data/processed/task2/features/*.{npy,json}`、`data/processed/task2/patches/patch_dinov2_vitb14.npy`（float16，约 236 MB）；删除对应文件即可强制重算。

### 3. 一键运行

在 `tasks/task2-image-anomaly/` 下：

```powershell
# 单个配置（exp_id 默认 <YYYYMMDD-HHMM>_<配置名>；结果目录已存在时拒绝覆盖，符合协议）
.\.venv\Scripts\python.exe -m src.run --config configs\e2_dinov2_vitb14_logreg.yaml

# 全量配置（E0–E4；已评估过的配置名自动跳过，加 --force 强跑）
.\.venv\Scripts\python.exe -m src.run_batch "*.yaml"
```

也可在仓库根目录用 `run_experiment.py` 调起单个配置：

```powershell
python tasks/task2-image-anomaly/run_experiment.py --config tasks/task2-image-anomaly/configs/e2_dinov2_vitb14_logreg.yaml
```

每个配置写出 `results/<exp_id>/{config.json, metrics.json, run.log, predictions.csv}`。

### 4. 汇总与图

```powershell
.\.venv\Scripts\python.exe -m src.summarize     # → figures/summary_table.md / .csv
.\.venv\Scripts\python.exe -m src.make_figures  # → report/figures/task2/fig_*.pdf
```

### 5. 评测口径与防泄漏

- 按类别独立建模；每 seed 在该类 250 张训练图（200 good / 50 bad）内做**分层 80/20 划分**得到 train-part（200 张：160 good + 40 bad）与 val（50 张：40 good + 10 bad）；**测试集（hazelnut 55 / zipper 47）只在最终评估时使用**。
- 单类方法只用 train-part 的 GOOD（160 张）拟合；有监督方法用 train-part 的 good+bad；超参网格按 per-category **验证集 AUROC** 选择；阈值只在验证集（`val_f1`，平台中位数）或 train-part GOOD 分位数（`good_qXX`）上确定；冻结后才对测试集打分。
- 必报指标：AUROC / AP / F1 / Precision / Recall / Accuracy、混淆矩阵、分类别 + macro、阈值；随机方法 3 seeds（0,1,2）报 mean±std；另对代表 seed（seed 0）做 1000 次分层 bootstrap 给出测试集 95% CI（post-hoc 参考）。
- `metrics.json` 中 `git_commit` 记录运行时代码提交，`predictions.csv` 为代表 seed 的 102 条测试预测（`path, score, pred, label, category`），`label` 仅用于评估。

### 6. 预期耗时 / 硬件

（全量干净重跑完成后在实验日志中补实测耗时表）

## 目录结构

```text
tasks/task2-image-anomaly/
├── README.md
├── requirements.txt
├── run_experiment.py        # 仓库根目录调起单个配置的入口
├── configs/                 # YAML 配置（E0–E4，每配置一个实验）
├── src/
│   ├── paths.py             # 路径解析（DM_DATA_ROOT）
│   ├── data.py              # 602 张 manifest、读图/resize/缓存、verify_dataset、load_test_labels（仅评估）
│   ├── features/            # classical.py（colorhist/hog/lbp/glcm/gabor/edge）/ deep.py / patch.py + 缓存注册 get_feature
│   ├── models.py            # 单类（OCSVM/IForest/LOF/PCA重构/Mahalanobis/kNN）与有监督（LogReg/SVM/HGB/RF/MLP）模型
│   ├── patch_models.py      # PaDiM / PatchCore-lite（patch token 级单类模型）
│   ├── finetune.py          # ResNet-18 微调（BCE，val AUROC 早停）
│   ├── evaluate.py          # 阈值规则、图像级二分类指标、macro、分层 bootstrap CI
│   ├── run.py               # 单配置端到端：特征→拟合/选参→阈值→评估→落盘
│   ├── run_batch.py         # 批量运行（按配置名跳过已完成）
│   ├── summarize.py         # 汇总 summary_table.{md,csv}
│   └── make_figures.py      # 生成 report/figures/task2/*.pdf
├── results/<exp_id>/        # config.json, metrics.json, run.log, predictions.csv
├── figures/                 # summary_table.md / .csv
└── report_assets/summary.md # 最佳实验摘要（供报告整合）
```

## 实验日志

（待全量运行后补齐）