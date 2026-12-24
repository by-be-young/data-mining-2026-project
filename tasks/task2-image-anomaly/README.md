# 任务 2：图像异常检测（hazelnut / zipper）

| 项 | 内容 |
|---|---|
| Owner | 吴昌骏（@by-be-young） |
| 分支 | `task2-image-anomaly` |
| 上下文包 | [`docs/tasks/task2-image-anomaly.md`](../../docs/tasks/task2-image-anomaly.md) |
| 数据 | `data/raw/DM_2026_Dataset/Image_Anomaly_Detection/`（hazelnut、zipper，共 602 张） |
| 状态 | DONE（PR #4 已并入 `main`，见 [`docs/status.md`](../../docs/status.md)） |
| 当前最佳 exp_id | `20261222-1634_e2_dinov2_vits14_logreg`（主方案：DINOv2 ViT-S/14 + 标准化 + LogReg） |
| 核心指标（macro AUROC / AP / F1） | 1.0000±0.0000 / 1.0000±0.0000 / 0.9712±0.0082（3 seeds）；P 0.9896、R 0.9556、Acc 0.9838 |
| 预注册主骨干对照 | `20261222-1633_e2_dinov2_vitb14_logreg`（DINOv2 ViT-B/14 + LogReg）：AUROC 0.9994±0.0004、AP 0.9986±0.0010、F1 0.9176±0.0544 |

> 45 个配置（E0–E4）全部完成：43 个配置来自干净提交 `4564205`，2 个受阈值/CSV 导出精度问题影响的 OCSVM 配置（`e0_classical_ocsvm`、`e0_hog_ocsvm`）按原配置在干净提交 `4a68cd7` 上重导出（旧记录原样保留并在 `results/superseded.json` 登记，不计入现行汇总；3 seeds 汇总指标不变）。汇总见 [`figures/summary_table.md`](figures/summary_table.md)，报告素材见 [`report_assets/summary.md`](report_assets/summary.md)。

## 环境与运行

### 1. 环境安装

Python 3.11+（已在 **Python 3.13.16 / Windows 11 / 纯 CPU** 验证；CPU 即可跑完全部配置，无需 GPU）。在 `tasks/task2-image-anomaly/` 下：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` 锁定：numpy 2.5.5、scipy 1.18.1、scikit-learn 1.10.0、scikit-image 0.26.0、pillow 13.0.0、opencv-python-headless 5.1.0.95、matplotlib 3.11.2、pandas 3.1.2、PyYAML 6.0.5、tqdm 4.70.2、torch 2.16.0（CPU）、torchvision 0.29.2、timm 1.0.32、huggingface_hub 2.8.0、safetensors 0.8.0。

> 深度特征权重（ResNet-50 / ConvNeXt-Tiny / ViT-B/16 / CLIP ViT-B/16 / DINOv2 ViT-S/14 / DINOv2 ViT-B/14）由 timm 从 Hugging Face Hub 自动下载（首次运行需联网；如访问受限可设 `$env:HF_ENDPOINT="https://hf-mirror.com"`）。预训练权重只作冻结特征提取器；E3 的 ResNet-18 微调只在 450 张训练集（含验证切分）上训练，**测试集 102 张只在最终评估时打分**。注意 scikit-learn 1.10 的 `LogisticRegression` 用 `alpha=1/C` 参数，本仓库 `models.py` 做了兼容（配置里仍写 `C`）。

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
.\.venv\Scripts\python.exe -m src.run --config configs\e2_dinov2_vits14_logreg.yaml

# 全量 45 个配置（E0–E4；已评估过的配置名自动跳过，加 --force 强跑）
.\.venv\Scripts\python.exe -m src.run_batch "*.yaml"
```

也可在仓库根目录用 `run_experiment.py` 调起单个配置：

```powershell
python tasks/task2-image-anomaly/run_experiment.py --config tasks/task2-image-anomaly/configs/e2_dinov2_vits14_logreg.yaml
```

每个配置写出 `results/<exp_id>/{config.json, metrics.json, run.log, predictions.csv}`。

### 4. 汇总与图

```powershell
.\.venv\Scripts\python.exe -m src.summarize     # → figures/summary_table.md / .csv
.\.venv\Scripts\python.exe -m src.make_figures  # → report/figures/task2/*.pdf（默认 --final-config e2_dinov2_vits14_logreg）
.\.venv\Scripts\python.exe -m unittest discover -s tests -v   # CSV 回读一致性校验（45 个现行结果）
```

`tests/test_predictions_csv.py` 对每个现行 `results/<exp_id>/predictions.csv` 按类别回读 `label`/`pred` 算混淆矩阵、按 `label`/`score` 算 AUROC 与 AP，再与 `metrics.json` 的 `test_per_seed["0"].per_category`、macro 对比，并检查 `pred == (score >= 原始阈值)`；旧记录（`results/superseded.json`）保留但不参与校验。

### 5. 评测口径与防泄漏

- 按类别独立建模；每 seed 在该类 250 张训练图（200 good / 50 bad）内做**分层 80/20 划分**得到 train-part（200 张：160 good + 40 bad）与 val（50 张：40 good + 10 bad）；**测试集（hazelnut 55 / zipper 47）只在最终评估时使用**。
- 单类方法只用 train-part 的 GOOD（160 张）拟合；有监督方法用 train-part 的 good+bad；超参网格按 per-category **验证集 AUROC** 选择；阈值只在验证集（`val_f1`，平台中位数）或 train-part GOOD 分位数（`good_qXX`）上确定；冻结后才对测试集打分。
- 必报指标：AUROC / AP / F1 / Precision / Recall / Accuracy、混淆矩阵、分类别 + macro、阈值；随机方法 3 seeds（0,1,2）报 mean±std；另对代表 seed（seed 0）做 1000 次分层 bootstrap 给出测试集 95% CI（post-hoc 参考）。
- `metrics.json` 中 `git_commit` 记录运行时代码提交，`predictions.csv` 为代表 seed 的 102 条测试预测（`path, score, pred, label, category`），`label` 仅用于评估。分类、bootstrap 与 `predictions.csv` 共用原始（未舍入）阈值；`score` 以 `.17g` 可往返浮点精度写出，阈值在 `metrics.json` 中保存原始值，仅在日志/展示时舍入。43 个配置的 `git_commit` 为 `4564205`，重导出的 2 个 OCSVM 配置为 `4a68cd7`。

### 6. 预期耗时 / 硬件

本机：Windows 11、Pure CPU（未装 CUDA torch）、602 张图像统一缓存为 224×224 RGB。

| 阶段 | 耗时（实测，CPU） |
|---|---|
| 特征提取（一次性，之后走缓存） | 经典特征 0.8–2.3 s（classical 1693 维约 1 s）；ResNet-50 15.1 s、ConvNeXt-Tiny 17.2 s、DINOv2 ViT-S/14 19.4 s、CLIP ViT-B/16 46.5 s、ViT-B/16 48.8 s、DINOv2 ViT-B/14 62.3 s；DINOv2 ViT-B/14 翻转增强 hflip 76.8 s / vflip 75.7 s；patch tokens（602×256×768，float16）62.6 s |
| 全量 45 个配置（特征已缓存） | **33.7 min**（`runtime_sec` 合计 2021.5 s；最长：ResNet-18 联合微调 494.9 s、无增强微调 396.4 s、按类微调 344.4 s、ViT-B/14 aug 162.2 s、PaDiM 77.6 s、CLIP Mahalanobis 77.6 s） |
| 单个配置（特征已缓存） | 约 4–500 s；主方案（ViT-S/14 + LogReg，3 seeds×2 类）3.9 s |

## 结果速览

最终推荐 `20261222-1634_e2_dinov2_vits14_logreg`（DINOv2 ViT-S/14 384 维冻结特征 + StandardScaler + Logistic Regression，阈值=验证集 F1 最大，3 seeds）：

| 类别 / 汇总 | AUROC | AP | F1 | P | R | Acc |
|---|---|---|---|---|---|---|
| hazelnut（test 55：40 good / 15 bad） | 1.0000 | 1.0000 | 0.9654±0.0292 | 0.9792 | 0.9556 | 0.9818 |
| zipper（test 47：32 good / 15 bad） | 1.0000 | 1.0000 | 0.9770±0.0163 | 1.0000 | 0.9556 | 0.9858 |
| **macro** | **1.0000±0.0000** | **1.0000±0.0000** | **0.9712±0.0082** | **0.9896** | **0.9556** | **0.9838** |

- 代表 seed 0 阈值：hazelnut 0.1890、zipper 0.6080；混淆矩阵 hazelnut `[[40,0],[0,15]]`、zipper `[[32,0],[1,14]]`（仅 1 张 zipper bad 漏检）。测试集分层 bootstrap 95% CI（post-hoc）：macro F1 [0.9444, 1.0000]。
- 预注册骨干 DINOv2 ViT-B/14 + LogReg（`20261222-1633_e2_dinov2_vitb14_logreg`）：AUROC 0.9994±0.0004、AP 0.9986±0.0010、F1 0.9176±0.0544。选 ViT-S/14 为主方案的理由是同一 DINOv2 家族内验证集 F1 更高（0.9912 vs 0.9762）、参数少 4 倍（21.6M vs 85.7M）；验证集只有 50 张/类，val 上的差距只相当于 1 张图，不足以严格区分 0.99+ 配置，报告已如实说明。
- 各实验组最佳：E0 `20261222-1627_e0_classical_pca_recon`（AUROC 0.8578 / F1 0.7070）；E1 `20261222-1630_e1_dinov2_vits14_mahalanobis`（AUROC 0.9705 / F1 0.8865）；E2 主方案（1.0000 / 0.9712）；E3 `20261222-1635_e3_patchknn_dinov2_vitb14`（0.9875 / 0.9028）与 `20261222-1641_e3_resnet18_finetune_joint`（0.9958 / 0.9299）；E4 增益不显著（详见 [`report_assets/summary.md`](report_assets/summary.md) 第 3 节）。

## 目录结构

```text
tasks/task2-image-anomaly/
├── README.md
├── requirements.txt
├── run_experiment.py        # 仓库根目录调起单个配置的入口
├── configs/                 # 45 份 YAML（E0–E4，每配置一个实验）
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
├── tests/
│   └── test_predictions_csv.py  # 从 predictions.csv 回读复算并对照 metrics.json
├── results/<exp_id>/        # config.json, metrics.json, run.log, predictions.csv
├── results/superseded.json  # 旧记录索引（保留审计，不进入现行汇总）
├── figures/                 # summary_table.md / .csv
└── report_assets/summary.md # 最佳实验摘要（供报告整合）
```

## 实验日志

> E0–E4 共 45 个配置全部完成：43 个来自 2026-12-22 干净重跑（`git_commit = 4564205`）；`e0_classical_ocsvm`、`e0_hog_ocsvm` 为修复代表 seed 阈值舍入与 CSV 精度后按原配置重导出（`git_commit = 4a68cd7`），3 seeds 指标与原记录相同，旧 exp_id（`20261222-1627_e0_classical_ocsvm`、`20261222-1628_e0_hog_ocsvm`）原样保留于 `results/` 并在 `results/superseded.json` 登记。表中为 3 seeds（0,1,2）的测试集 macro 指标：AUROC / AP / F1 为 mean±std，P / R / Acc 为 3 seeds 均值，`val AUROC` 为验证集 macro AUROC 均值；`h/z` 为 hazelnut / zipper 两类各自均值。逐行数字来自 `results/<exp_id>/metrics.json`，完整字段见 `figures/summary_table.{md,csv}`。

| exp_id | 特征 / 预处理 | 模型 | val AUROC | AUROC | AP | F1 | 结论 |
|---|---|---|---|---|---|---|---|
| `20261222-1626_e0_classical_iforest` | classical 1693d | IForest | 0.8087 | 0.7751±0.0045 | 0.6772±0.0215 | 0.5443±0.0357 | 经典特征单类最弱；IForest 不如同特征 OCSVM/LOF |
| `20261222-1627_e0_classical_lof` | classical Std | LOF | 0.9058 | 0.8099±0.0083 | 0.7424±0.0031 | 0.6637±0.0293 | 局部密度方法，介于 OCSVM 与 IForest 之间 |
| `20261222-1734_e0_classical_ocsvm` | classical Std | OCSVM-RBF | 0.8994 | 0.8362±0.0314 | 0.7331±0.0244 | 0.7261±0.0131 | 拼接特征 OCSVM：AUROC 0.8362，F1 0.7261 为 E0 最高 |
| `20261222-1627_e0_classical_pca_recon` | classical Std | PCA 重构 | 0.9113 | 0.8578±0.0067 | 0.7715±0.0062 | 0.7070±0.0467 | 与 HOG 基本并列 E0 最高 AUROC（0.8578 vs 0.8579），F1 0.7070 更均衡 |
| `20261222-1627_e0_colorhist_ocsvm` | colorhist 288d Std | OCSVM-RBF | 0.6590 | 0.6267±0.0401 | 0.5414±0.0163 | 0.3411±0.0956 | 颜色直方图区分力弱（AUROC 0.6267，F1 0.3411） |
| `20261222-1627_e0_gabor_ocsvm` | gabor 48d Std | OCSVM-RBF | 0.8750 | 0.8224±0.0039 | 0.7657±0.0057 | 0.6268±0.0281 | 多尺度纹理 AUROC 0.8224，阈值差拖累 F1（0.6268） |
| `20261222-1627_e0_glcm_ocsvm` | glcm 18d Std | OCSVM-RBF | 0.7017 | 0.6344±0.0167 | 0.5735±0.0119 | 0.5040±0.0783 | 灰度共生统计偏弱（0.6344） |
| `20261222-1735_e0_hog_ocsvm` | hog 1296d Std | OCSVM-RBF | 0.8967 | 0.8579±0.0110 | 0.6819±0.0166 | 0.6276±0.1094 | 单特征最高 AUROC 0.8579；zipper 0.9469 / hazelnut 0.7689 |
| `20261222-1628_e0_lbp_ocsvm` | lbp 40d Std | OCSVM-RBF | 0.5908 | 0.6300±0.0509 | 0.4284±0.0457 | 0.4292±0.0510 | LBP 几乎无区分力（AUROC 0.6300，F1 0.4292） |
| `20261222-1628_e1_clip_vitb16_mahalanobis` | CLIP ViT-B/16 768d Std | Mahalanobis | 0.9738 | 0.9295±0.0048 | 0.8588±0.0065 | 0.7159±0.0139 | CLIP 全局特征 0.9295，弱于 DINOv2 家族 |
| `20261222-1629_e1_convnext_tiny_mahalanobis` | ConvNeXt-Tiny 768d Std | Mahalanobis | 0.9767 | 0.9673±0.0014 | 0.9398±0.0021 | 0.8253±0.0082 | 0.9673，两类较均衡（h F1 0.8672 / z 0.7833） |
| `20261222-1629_e1_dinov2_vitb14_iforest` | DINOv2 ViT-B/14 768d | IForest | 0.8800 | 0.9004±0.0078 | 0.8533±0.0150 | 0.7416±0.0420 | 高维特征上 IForest 弱于距离类方法（0.9004） |
| `20261222-1630_e1_dinov2_vitb14_knn` | DINOv2 ViT-B/14 L2 | kNN(k=5) | 0.8992 | 0.9326±0.0020 | 0.9042±0.0013 | 0.7996±0.0119 | 0.9326，弱于 Mahalanobis 与 PCA 重构 |
| `20261222-1630_e1_dinov2_vitb14_mahalanobis` | DINOv2 ViT-B/14 768d Std | Mahalanobis | 0.9600 | 0.9578±0.0023 | 0.9432±0.0050 | 0.8402±0.0192 | 预注册骨干单类基线：0.9578 / F1 0.8402 |
| `20261222-1630_e1_dinov2_vitb14_pca_recon` | DINOv2 ViT-B/14 768d Std | PCA 重构 | 0.9646 | 0.9592±0.0037 | 0.9455±0.0048 | 0.8516±0.0023 | 略高于 Mahalanobis（0.9592 / F1 0.8516） |
| `20261222-1630_e1_dinov2_vits14_mahalanobis` | DINOv2 ViT-S/14 384d Std | Mahalanobis | 0.9675 | 0.9705±0.0003 | 0.9674±0.0012 | 0.8865±0.0369 | **E1 最佳 F1 0.8865**、AUROC 0.9705；384 维半尺寸 |
| `20261222-1630_e1_resnet50_mahalanobis` | ResNet-50 2048d Std | Mahalanobis | 0.8721 | 0.8386±0.0304 | 0.7110±0.0408 | 0.5423±0.0798 | ImageNet 监督特征单类最弱（0.8386 / F1 0.5423） |
| `20261222-1631_e1_vit_b16_mahalanobis` | ViT-B/16 768d Std | Mahalanobis | 0.9492 | 0.9837±0.0013 | 0.9612±0.0045 | 0.8092±0.0462 | AUROC 0.9837 为 E1 最高，但 F1 仅 0.8092（z F1 0.7433） |
| `20261222-1632_e2_classical_logreg` | classical 1693d Std | LogReg | 0.9871 | 0.8897±0.0215 | 0.8372±0.0216 | 0.7297±0.0262 | 手工特征有监督 0.8897，远低于深度特征 |
| `20261222-1632_e2_clip_vitb16_logreg` | CLIP ViT-B/16 Std | LogReg | 1.0000 | 0.9536±0.0020 | 0.9349±0.0054 | 0.8216±0.1019 | val AUROC 1.0000 但 test 0.9536：小验证集过拟合的典型 |
| `20261222-1632_e2_convnext_tiny_logreg` | ConvNeXt-Tiny Std | LogReg | 0.9988 | 0.9860±0.0032 | 0.9767±0.0040 | 0.9053±0.0181 | 0.9860 / F1 0.9053（h F1 0.9655、z 0.8450） |
| `20261222-1632_e2_dinov2_vitb14_hgb` | DINOv2 ViT-B/14 | HistGB | 0.9883 | 0.9831±0.0036 | 0.9673±0.0021 | 0.9053±0.0112 | 0.9831 / F1 0.9053，树模型弱于线性/核方法 |
| `20261222-1633_e2_dinov2_vitb14_logreg` | DINOv2 ViT-B/14 Std | LogReg | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9176±0.0544 | 预注册主配置：0.9994 / AP 0.9986 / F1 0.9176 |
| `20261222-1633_e2_dinov2_vitb14_mlp` | DINOv2 ViT-B/14 Std | MLP(128) | 0.9996 | 0.9986±0.0010 | 0.9968±0.0023 | 0.9433±0.0434 | 0.9986 / F1 0.9433 |
| `20261222-1633_e2_dinov2_vitb14_rf` | DINOv2 ViT-B/14 | RF | 0.9892 | 0.9906±0.0108 | 0.9830±0.0173 | 0.9404±0.0435 | 0.9906 / F1 0.9404（zipper F1 0.9677） |
| `20261222-1634_e2_dinov2_vitb14_svm` | DINOv2 ViT-B/14 Std | RBF-SVC | 0.9975 | 0.9997±0.0004 | 0.9993±0.0010 | 0.9234±0.0528 | AUROC 0.9997 最高 / F1 0.9234 |
| `20261222-1634_e2_dinov2_vits14_logreg` | DINOv2 ViT-S/14 Std | LogReg | 0.9983 | 1.0000±0.0000 | 1.0000±0.0000 | 0.9712±0.0082 | **主方案**：AUROC/AP 1.0000，F1 0.9712±0.0082，Acc 0.9838 |
| `20261222-1634_e2_resnet50_logreg` | ResNet-50 Std | LogReg | 0.9371 | 0.9654±0.0072 | 0.9473±0.0092 | 0.8394±0.0117 | 0.9654 / F1 0.8394，弱于 ConvNeXt-Tiny |
| `20261222-1634_e2_vit_b16_logreg` | ViT-B/16 Std | LogReg | 0.9946 | 0.9915±0.0047 | 0.9862±0.0062 | 0.8633±0.0639 | 0.9915 / F1 0.8633 |
| `20261222-1634_e3_padim_dinov2_vitb14` | DINOv2 patch 16×16×768 | PaDiM | 0.9900 | 0.9713±0.0058 | 0.9410±0.0149 | 0.8548±0.0142 | 验证集网格选 d=64/top-5 均值：0.9713 / F1 0.8548（h 0.7450、z 0.9647） |
| `20261222-1635_e3_patchknn_dinov2_vitb14` | DINOv2 patch 16×16×768 | PatchCore-lite | 0.9858 | 0.9875±0.0092 | 0.9734±0.0211 | 0.9028±0.0315 | 0.9875 / F1 0.9028；patch 热力图可解释 |
| `20261222-1636_e3_resnet18_finetune` | ResNet-18 原图 | 微调 per-category | 0.9904 | 0.9847±0.0216 | 0.9836±0.0232 | 0.9164±0.0621 | 0.9847 / F1 0.9164，低于联合微调 |
| `20261222-1641_e3_resnet18_finetune_joint` | ResNet-18 原图 | 微调 joint | 0.9992 | 0.9958±0.0029 | 0.9930±0.0051 | 0.9299±0.0416 | **E3 最佳**：0.9958 / AP 0.9930 / F1 0.9299（495 s） |
| `20261222-1650_e4_dinov2_vitb14_logreg_aug` | ViT-B/14 Std，增强 hflip+vflip | LogReg | 0.9992 | 0.9992±0.0007 | 0.9980±0.0016 | 0.9220±0.0698 | 增强：0.9992 / F1 0.9220，与基线持平 |
| `20261222-1653_e4_dinov2_vitb14_logreg_tta` | ViT-B/14 Std，TTA(3 views) | LogReg | 0.9992 | 0.9989±0.0008 | 0.9974±0.0018 | 0.8992±0.0798 | TTA：0.9989 / F1 0.8992 |
| `20261222-1652_e4_dinov2_vitb14_logreg_aug_tta` | ViT-B/14 Std，aug+TTA | LogReg | 0.9996 | 0.9994±0.0008 | 0.9987±0.0018 | 0.9250±0.0568 | aug+TTA：0.9994 / F1 0.9250（方差大） |
| `20261222-1652_e4_dinov2_vitb14_logreg_l2` | ViT-B/14 L2 | LogReg | 0.9925 | 0.9928±0.0022 | 0.9859±0.0043 | 0.9083±0.0579 | L2 归一化变差：0.9928 / F1 0.9083 |
| `20261222-1653_e4_dinov2_vitb14_logreg_raw` | ViT-B/14 原始特征 | LogReg | 0.9983 | 0.9988±0.0008 | 0.9973±0.0019 | 0.9195±0.0539 | 不标准化：0.9988 / F1 0.9195，与标准化持平 |
| `20261222-1653_e4_dinov2_vitb14_logreg_thr_goodq95` | ViT-B/14 Std；good q95 | LogReg | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.8449±0.0372 | 阈值 good q95：R 1.0 但 P 0.7350，F1 0.8449 |
| `20261222-1653_e4_dinov2_vitb14_logreg_thr_goodq99` | ViT-B/14 Std；good q99 | LogReg | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9110±0.0265 | 阈值 good q99：F1 0.9110（P 0.8493 / R 0.9889） |
| `20261222-1653_e4_dinov2_vitb14_logreg_thr_youden` | ViT-B/14 Std；val Youden | LogReg | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9176±0.0544 | Youden 阈值：F1 0.9176，与 val_f1 相同 |
| `20261222-1653_e4_fusion_dinov2_resnet50_logreg` | DINOv2+ResNet-50 concat 2816d | LogReg | 0.9888 | 0.9808±0.0133 | 0.9738±0.0149 | 0.8821±0.0317 | 特征级融合：0.9808 / F1 0.8821，低于单 DINOv2 |
| `20261222-1653_e4_fusion_score_mahalanobis_logreg` | ViT-B/14 Std（分数融合） | Mahalanobis+LogReg | 0.9996 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9114±0.0493 | 分数级融合：0.9994 / F1 0.9114；6 个组合中 4 个权重选 0（=纯 LogReg） |
| `20261222-1654_e4_resnet18_finetune_noaug` | ResNet-18 原图 | 微调 per-category 无增强 | 1.0000 | 0.9825±0.0129 | 0.9754±0.0171 | 0.9010±0.0583 | 去增强：0.9825 / F1 0.9010，低于有增强（0.9847 / 0.9164） |
| `20261222-1653_e4_dinov2_vitb14_mahalanobis_aug_tta` | ViT-B/14 Std，aug+TTA | Mahalanobis | 0.9688 | 0.9680±0.0022 | 0.9488±0.0031 | 0.8076±0.0231 | AUROC 0.9578→0.9680 但 F1 0.8402→0.8076 |

### 关键结论

1. **经典特征单类基线（E0）偏弱且看类别**：拼接 classical（1693 维）+ PCA 重构 0.8578、OCSVM 0.8362、LOF 0.8099、IForest 0.7751；单特征 HOG 0.8579、Gabor 0.8224 尚可，colorhist/LBP/GLCM 只有 0.62–0.63。zipper 明显好于 hazelnut（如 OCSVM 两类 AUROC 0.7256 / 0.9469）。
2. **深度特征单类（E1）大幅提升**：DINOv2 系列最佳（ViT-S/14 Mahalanobis 0.9705 / F1 0.8865；ViT-B/14 PCA 重构 0.9592、Mahalanobis 0.9578）；ViT-B/16 AUROC 0.9837 最高但 F1 0.8092；ResNet-50 仅 0.8386。
3. **有监督线性分类器（E2）接近饱和**：DINOv2 ViT-B/14 + LogReg 0.9994 / F1 0.9176，同特征上 SVM 0.9997、MLP 0.9986；换 ViT-S/14 后 AUROC/AP 1.0000、F1 0.9712。CLIP ViT-B/16 的 val AUROC 1.0000 但 test 0.9536，说明小验证集（50 张/类）上的 val 满分不可靠。
4. **微调与 patch 方法（E3）**：ResNet-18 两类联合微调 0.9958 / F1 0.9299（比按类分别微调 0.9847 / 0.9164 更好，但 CPU 上 495 s）；PatchCore-lite 0.9875 / F1 0.9028；PaDiM 0.9713 / F1 0.8548（hazelnut 仅 0.7450）。
5. **消融（E4，ViT-B/14 + LogReg 基线 0.9994 / 0.9176）**：增强+TTA 无明显增益（0.9994 / 0.9250）；不标准化与标准化持平，L2 归一化变差（0.9928）；good q95/q99 分位数阈值 F1 只有 0.8449 / 0.9110，不如验证集 F1 阈值（0.9176）；特征级融合掉到 0.9808，分数级融合与基线持平（权重多数选为纯 LogReg）；ResNet-18 去掉增强变差（0.9825 / 0.9010）。
6. **无泄漏**：测试标签只在评估阶段读取；网格搜索在验证集上做；阈值仅用 val 或 train-part good；45 个配置分别在干净提交上跑完/重导出，未覆盖任何结果（2 个 OCSVM 配置按协议保留旧记录并换新 exp_id，未重新选参）。

## 复核修复记录（2026-12-22，PR #4）

复核发现 `src/run.py` 代表 seed 的阈值先舍入到 6 位再用于 bootstrap 与 `predictions.csv`，且 CSV 的 `score` 只写 8 位小数：OCSVM 的 decision 分数密集在 0.01/0.05 附近，前者直接改变 `pred`（hazelnut 全判为 good、zipper 大量 FP），后者把大量不同分数压成并列值（zipper AUROC 由 0.9552 掉到 0.5000）。修复与重导出如下：

- **修复**：代表 seed 阈值不再舍入，分类、bootstrap 与 `predictions.csv` 共用原始阈值；`score` 以 `.17g` 写出（IEEE-754 double 可往返）；`threshold`、`test_per_seed[*].threshold`、`threshold_mean`、`threshold_per_seed` 保存原始值，仅日志/展示舍入。其它 43 个配置经回读校验原本即可复现 `metrics.json`（其 `predictions.csv` 保持原样未动）。
- **受影响与重导出**（按原配置、不重新选参；3 seeds 汇总指标与旧记录一致，仅代表 seed 的 CSV、bootstrap F1 CI 与阈值展示修正）：
  - `e0_classical_ocsvm`：旧 `20261222-1627_e0_classical_ocsvm` → 新 `20261222-1734_e0_classical_ocsvm`；新记录代表 seed 混淆矩阵 hazelnut `[32,8,5,10]`、zipper `[28,4,0,15]`（与 `metrics.json` 一致），bootstrap macro F1 95% CI 由退化的 [0.25, 0.2885] 修正为 [0.6347, 0.8387]。
  - `e0_hog_ocsvm`：旧 `20261222-1628_e0_hog_ocsvm` → 新 `20261222-1735_e0_hog_ocsvm`；新记录代表 seed 混淆矩阵 hazelnut `[33,7,3,12]`、zipper `[27,5,0,15]`（与 `metrics.json` 一致），bootstrap macro F1 95% CI 由 [0.4608, 0.6855] 修正为 [0.6878, 0.8698]。
- **回归测试**：`tests/test_predictions_csv.py`（`python -m unittest discover -s tests -v`）校验全部 45 个现行结果：CSV 行数/类别计数、按类与 macro 的 AUROC/AP/F1/P/R/Acc 与混淆矩阵逐项等于 `metrics.json` 代表 seed 结果、`pred == (score >= 原始阈值)`、旧记录保留且指向有效替身。