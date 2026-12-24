# 任务 1：图像无监督聚类

| 项 | 内容 |
|---|---|
| Owner | 吴昌骏（@by-be-young） |
| 分支 | `task1-cluster` |
| 上下文包 | [`docs/tasks/task1-cluster.md`](../../docs/tasks/task1-cluster.md) |
| 数据 | `data/raw/DM_2026_Dataset/Cluster/` |
| 状态 | DONE（PR #1 已并入 `main`，见 [`docs/status.md`](../../docs/status.md)） |
| 当前最佳 exp_id | `20261221-2050_e2_dinov2_vitb14_kmeans`（主方案：DINOv2 ViT-B/14 + L2 + KMeans） |
| 核心指标（ACC / NMI / ARI） | 1.0000 / 1.0000 / 1.0000（10 seeds，std 0）；Silhouette 0.9088；CH 1100.9；DB 0.5162 |
| 内部指标最优变体 | `20261221-2051_e4_dinov2_pca64_l2_kmeans`（L2→PCA64→L2→KMeans，64 维）：ACC 1.0000，Silhouette 0.9328 |

> 31 个配置全部来自干净提交 `0663a02`（`metrics.json` 的 `git_commit` 一致），汇总见 [`figures/summary_table.md`](figures/summary_table.md)；报告素材见 [`report_assets/summary.md`](report_assets/summary.md)。

## 环境与运行

### 1. 环境安装

Python 3.11+（已在 **Python 3.13.9 / Windows 11 / 纯 CPU** 验证；无需 GPU）。在 `tasks/task1-cluster/` 下：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` 锁定：numpy 2.5.5、scipy 1.18.1、scikit-learn 1.10.0、scikit-image 0.26.0、pillow 13.0.0、opencv-python-headless 5.1.0.95、matplotlib 3.11.2、pandas 3.1.2、PyYAML 6.0.5、tqdm 4.70.2、umap-learn 0.6.1、torch 2.16.0（CPU）、torchvision 0.29.2、timm 1.0.32、huggingface_hub 2.8.0、safetensors 0.8.0。

> 深度特征权重由 timm 从 Hugging Face Hub 自动下载（首次运行需联网；如访问受限可设 `$env:HF_ENDPOINT="https://hf-mirror.com"`）。DINOv2 ViT-B/14 权重约 346 MB。预训练权重只作冻结特征提取器，**不做任何微调**，不涉及标签。

### 2. 数据前置

- `DM_DATA_ROOT`（缺省 `<repo>/data/raw/DM_2026_Dataset`，可用环境变量覆盖）下需存在 `Cluster/dataset/001.png … 600.png`（600 张）与 `Cluster/cluster_labels.json`（600 条，**只在评估阶段读取**）。
- 解压方式：把课程包 `DM_2026_Dataset.zip` 解压到 `data/raw/`，再把其中的 `Cluster.zip` 解压到 `data/raw/DM_2026_Dataset/Cluster/`。
- 核对数据事实（应输出 600 张、6 类各 100、四种分辨率）：

```powershell
.\.venv\Scripts\python.exe -c "from src import data; import json; print(json.dumps(data.verify_dataset(), ensure_ascii=False, indent=1))"
```

- 派生缓存（均为可重算的 gitignored 数据）：`data/processed/task1/images/rgb_{32,224}.npy`、`data/processed/task1/features/*.{npy,json}`；删除对应文件即可强制重算。

### 3. 一键运行

在 `tasks/task1-cluster/` 下：

```powershell
# 单个配置（exp_id 默认 <YYYYMMDD-HHMM>_<配置名>；结果目录已存在时拒绝覆盖，符合协议）
.\.venv\Scripts\python.exe -m src.run --config configs\e2_dinov2_vitb14_kmeans.yaml

# 全量 31 个配置（E0–E4；已评估过的配置名自动跳过，加 --force 强跑）
.\.venv\Scripts\python.exe -m src.run_batch "*.yaml"
```

也可在仓库根目录用 `run_experiment.py` 调起单个配置：

```powershell
python tasks/task1-cluster/run_experiment.py --config tasks/task1-cluster/configs/e2_dinov2_vitb14_kmeans.yaml
```

每个配置写出 `results/<exp_id>/{config.json, metrics.json, run.log, cluster_assignments.csv, label_mapping.json}`。

### 4. 汇总与图

```powershell
.\.venv\Scripts\python.exe -m src.summarize     # → figures/summary_table.md / .csv
.\.venv\Scripts\python.exe -m src.make_figures  # → report/figures/task1/fig_*.pdf（默认 --final-config e2_dinov2_vitb14_kmeans）
```

### 5. 预期耗时 / 硬件

| 阶段 | 耗时（本机 CPU，600 张 224×224） |
|---|---|
| 特征提取（一次性，之后走缓存） | 经典特征 1–11 s；深度特征 24.4 s（ConvNeXt-Tiny）、24.5 s（ResNet-50）、26.2 s（DINOv2 ViT-S/14）、86.9 s（DINOv2 ViT-B/14）、88.8 s（ViT-B/16）、91.6 s（CLIP ViT-B/16） |
| 首次全量 31 配置（含下载权重） | 约 25 min（其中模型下载约 7 min） |
| 特征已缓存后全量重跑 31 配置 | 约 1.5 min（实测 88 s） |
| 单个配置（特征已缓存） | 0.3–6.4 s |

## 目录结构

```text
tasks/task1-cluster/
├── README.md
├── requirements.txt
├── run_experiment.py        # 仓库根目录调起单个配置的入口
├── configs/                 # 31 份 YAML（E0–E4，每配置一个实验）
├── src/
│   ├── paths.py             # 路径解析（DM_DATA_ROOT）
│   ├── data.py              # 读图/resize/缓存、verify_dataset、load_labels（仅评估）
│   ├── features/            # pixel.py / classical.py / deep.py + 缓存注册 get_feature
│   ├── clustering.py        # kmeans / gmm / agglomerative / spectral / 过聚类+合并
│   ├── evaluate.py          # Hungarian ACC、NMI、ARI、Silhouette、CH、DB、跨种子稳定性
│   ├── run.py               # 单配置端到端：特征→无监督预处理→聚类→评估→落盘
│   ├── run_batch.py         # 批量运行（按配置名跳过已完成）
│   ├── summarize.py         # 汇总 summary_table.{md,csv}
│   └── make_figures.py      # 生成 report/figures/task1/*.pdf
├── results/<exp_id>/        # config.json, metrics.json, run.log, cluster_assignments.csv, label_mapping.json
├── figures/                 # summary_table.md / .csv
└── report_assets/summary.md # 最佳实验摘要（供报告整合）
```

## 实验日志

> 最小实验矩阵 E0–E4 全部完成（31 个配置）。所有数字来自对应 `results/<exp_id>/metrics.json`；随机算法 10 seeds（0–9）报 mean±std（本表 std 全为 0，略去），确定性算法（agglomerative）只跑 seeds=[0]，稳定性记 n/a。`Silhouette` 除 `e0_pixel32_l2_kmeans` 为欧氏外均为 cosine。全部配置 `git_commit = 0663a02`。

| exp_id | 日期 | 特征 | 聚类算法 | ACC | NMI | ARI | Silhouette | 结论 |
|---|---|---|---|---|---|---|---|---|
| `20261221-2049_e0_pixel32_l2_kmeans` | 12-21 | pixel32（3072d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.6138 | E0 最弱基线：已饱和（ACC 1.0），Sil 仅 0.6138（欧氏） |
| `20261221-2050_e0_pixel32_pca50_kmeans` | 12-21 | pixel32 Std→PCA50→L2（50d） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8332 | 像素 PCA50 降维后 Sil 升至 0.8332 |
| `20261221-2050_e1_colorhist_kmeans` | 12-21 | colorhist（288d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8873 | 颜色信息足以分 6 类 |
| `20261221-2050_e1_gabor_kmeans` | 12-21 | gabor（48d, Std→L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.9083 | 48 维纹理特征，簇紧凑 |
| `20261221-2050_e1_glcm_kmeans` | 12-21 | glcm（18d, Std→L2） | KMeans | 0.9267 | 0.9262 | 0.8651 | 0.8684 | **唯一未满分**：44 张 pill 混入 bottle 簇、56 张 pill 单独成簇 |
| `20261221-2050_e1_handcrafted_kmeans` | 12-21 | handcrafted（1690d, Std→L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.7865 | 五种手工特征直接拼接无增益，簇更松散 |
| `20261221-2050_e1_hog_kmeans` | 12-21 | hog（1296d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.7614 | 形状信息可用但簇较散 |
| `20261221-2050_e1_lbp_kmeans` | 12-21 | lbp（40d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.9384 | **全表最高 Silhouette**（40 维，CH 7620.3，DB 0.3231） |
| `20261221-2050_e2_clip_vitb16_kmeans` | 12-21 | clip_vitb16（768d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8626 | CLIP 全局特征，深度特征中最低 |
| `20261221-2050_e2_convnext_tiny_kmeans` | 12-21 | convnext_tiny（768d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8805 | ConvNeXt-Tiny |
| `20261221-2050_e2_dinov2_vitb14_kmeans` | 12-21 | dinov2_vitb14（768d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.9088 | **主方案**：ACC/NMI/ARI 1.0，Sil 0.9088，CH 1100.9，DB 0.5162，stability 1.0 |
| `20261221-2050_e2_dinov2_vits14_kmeans` | 12-21 | dinov2_vits14（384d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.9168 | 深度特征中 Silhouette 最高（384 维） |
| `20261221-2050_e2_resnet50_kmeans` | 12-21 | resnet50（2048d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8778 | ResNet-50 |
| `20261221-2050_e2_vit_b16_kmeans` | 12-21 | vit_b16（768d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8990 | ViT-B/16（ImageNet-21k→1k） |
| `20261221-2050_e3_dinov2_agglomerative_average_cosine` | 12-21 | dinov2_vitb14 + L2 | Agglom（average, cosine，确定性） | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 与 KMeans 完全同一划分 |
| `20261221-2050_e3_dinov2_agglomerative_ward` | 12-21 | dinov2_vitb14 + L2 | Agglom（ward, euclidean，确定性） | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 与 KMeans 完全同一划分 |
| `20261221-2050_e3_dinov2_gmm_diag` | 12-21 | dinov2_vitb14 + L2 | GMM（diag，n_init=5） | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 与 KMeans 完全同一划分，stability 1.0 |
| `20261221-2050_e3_dinov2_gmm_full_pca64` | 12-21 | dinov2_vitb14 L2→PCAW64 | GMM（full，n_init=5） | 0.5913 | 0.6946 | 0.4620 | 0.0683 | **负面结果**：PCA 白化破坏几何 → 崩溃（stability 0.31） |
| `20261221-2050_e3_dinov2_gmm_full_pca64_nowhiten` | 12-21 | dinov2_vitb14 L2→PCA64→L2 | GMM（full，n_init=5） | 1.0000 | 1.0000 | 1.0000 | 0.9328 | 不白化的 PCA64+L2 + GMM-full：与 PCA64+L2 KMeans 同一划分 |
| `20261221-2050_e3_dinov2_overcluster18_ward_merge` | 12-21 | dinov2_vitb14 + L2 | 过聚类 KMeans K=18 → Ward 合并到 6 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 与 KMeans 完全同一划分 |
| `20261221-2050_e3_dinov2_spectral_nn` | 12-21 | dinov2_vitb14 + L2 | Spectral（kNN k=15，kmeans 指派） | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 与 KMeans 完全同一划分，stability 1.0 |
| `20261221-2050_e3_dinov2_spectral_rbf` | 12-21 | dinov2_vitb14 + L2 | Spectral（RBF，γ=median heuristic） | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 与 KMeans 完全同一划分，stability 1.0 |
| `20261221-2051_e4_dinov2_center_l2_kmeans` | 12-21 | dinov2_vitb14 Center→L2 | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.9098 | 中心化→L2 与基线基本持平 |
| `20261221-2051_e4_dinov2_nol2_kmeans` | 12-21 | dinov2_vitb14（不归一化，欧氏） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.7113 | 去掉 L2 归一化：ACC 仍 1.0 但 Sil 掉到 0.7113 |
| `20261221-2051_e4_dinov2_pca128_l2_kmeans` | 12-21 | dinov2_vitb14 L2→PCA128→L2 | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.9204 | PCA128+L2 |
| `20261221-2051_e4_dinov2_pca128_whiten_kmeans` | 12-21 | dinov2_vitb14 L2→PCAW128 | KMeans | 0.4345 | 0.3616 | 0.1458 | 0.0188 | **负面结果**：PCA 白化 128 维崩溃（stability 0.04） |
| `20261221-2051_e4_dinov2_pca64_l2_kmeans` | 12-21 | dinov2_vitb14 L2→PCA64→L2 | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.9328 | **内部指标最优变体**：64 维，Sil 0.9328，CH 1502.4，DB 0.4460 |
| `20261221-2051_e4_dinov2_pca64_whiten_kmeans` | 12-21 | dinov2_vitb14 L2→PCAW64 | KMeans | 0.6172 | 0.6966 | 0.4646 | 0.0725 | **负面结果**：PCA 白化 64 维崩溃（stability 0.31） |
| `20261221-2051_e4_fusion_dinov2_clip_l2_kmeans` | 12-21 | L2(DINOv2)⊕L2(CLIP)（1536d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8986 | 融合 CLIP：Sil 略低于单特征 DINOv2（0.9088） |
| `20261221-2051_e4_fusion_dinov2_clip_pca128_whiten_kmeans` | 12-21 | 融合特征 L2→PCAW128 | KMeans | 0.3860 | 0.3459 | 0.1240 | 0.0167 | **负面结果**：融合 + 白化同样崩溃（stability 0.07） |
| `20261221-2051_e4_fusion_dinov2_resnet50_l2_kmeans` | 12-21 | L2(DINOv2)⊕L2(ResNet-50)（2816d, L2） | KMeans | 1.0000 | 1.0000 | 1.0000 | 0.8968 | 融合 ResNet-50：Sil 0.8968，无增益 |

> 本表 ACC/NMI/ARI/Silhouette 为 10 seeds 均值（std 全为 0，略去）；std 见 `figures/summary_table.csv` 的 `*_std` 列与各 `metrics.json`。四个失败/边界配置的 mean±std（ACC）：`20261221-2050_e3_dinov2_gmm_full_pca64` 0.5913±0.1022、`20261221-2051_e4_dinov2_pca64_whiten_kmeans` 0.6172±0.0761、`20261221-2051_e4_dinov2_pca128_whiten_kmeans` 0.4345±0.0441、`20261221-2051_e4_fusion_dinov2_clip_pca128_whiten_kmeans` 0.3860±0.0500。

## 结果速览与结论

- **任务已饱和**：31 个配置中 29 个 ACC=NMI=ARI=1.000（含 32×32 像素基线），因此用 Silhouette / CH / DB、稳定性和维度/耗时区分方法优劣。
- **主方案** `20261221-2050_e2_dinov2_vitb14_kmeans`：DINOv2 ViT-B/14（768d，L2）+ KMeans，10 seeds 全部 ACC/NMI/ARI=1.0、Silhouette 0.9088、stability 1.0；混淆矩阵对角线全 100。
- **E3**：KMeans、GMM（diag / full-PCA64）、Ward、average/cosine、Spectral-RBF、Spectral-kNN、过聚类+Ward 合并全部得到同一划分（Sil 0.9088）；唯一失败为白化 PCA64 上的 GMM-full（ACC 0.5913±0.1022），对照 E4 可知罪魁是白化不是 GMM。按简单/稳定/快选 KMeans。
- **E4**：L2 归一化对内部指标关键（0.7113→0.9088）；PCA64+L2 最高 Silhouette 0.9328（768→64 维）；PCA 白化全部崩溃（0.43–0.62）；concat 融合（+CLIP 0.8986，+ResNet-50 0.8968）略低于单特征。
- **错误分析**：唯一未满分的 GLCM（0.9267）把 pill 拆成两簇、44 张并入 bottle 簇（瓶口与药片表面都光滑，18 维全局灰度共生统计缺空间信息）。
- **无泄漏**：`cluster_labels.json` 只在聚类结束后评估使用；主方案由文献先验预先确定；所有特征/预处理/算法/超参未用 ACC 挑选。

## 交付物与验收清单

- [x] 可复现代码 + 31 份配置 + 本 README（环境安装 / 数据前置 / 一键命令 / 预期耗时）
- [x] `results/<exp_id>/{config.json, metrics.json, run.log, cluster_assignments.csv, label_mapping.json}`（31 组，干净重跑，`git_commit=0663a02`）
- [x] 实验日志表（E0–E4，31 行）
- [x] 最终图 `report/figures/task1/fig_{feature_comparison,algorithm_comparison,ablation,confusion_matrix,tsne}.pdf`（`python -m src.make_figures` 生成）
- [x] `report_assets/summary.md`（最佳 exp_id、指标表、方法要点、结论）
- [x] `report/sections/task1.tex` 初稿（按 1.0–1.3 评分点组织）
- [x] `docs/status.md` 已更新（任务 1 行 + 工作日志）
- [ ] 交叉复核（林绍宁）通过

## 下一步

- [ ] 林绍宁 Review PR（抽查 `metrics.json` 与报告数字一致、确认未用标签调参）
- [ ] 12/25 起整合人把 `\input{sections/task1}` 合入 `report/course-report.tex` 并全量编译