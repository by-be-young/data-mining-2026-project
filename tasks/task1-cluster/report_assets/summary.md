# 任务 1 图像无监督聚类 · 最佳实验摘要

> 供报告整合直接取用。下述数字均来自 `tasks/task1-cluster/results/<exp_id>/metrics.json`（2026-12-21 干净重跑，全部 `git_commit = 0663a02be20bcabddbf3a19d3df4857de14b2b0a`）。
> 全量汇总表：`tasks/task1-cluster/figures/summary_table.{md,csv}`（由 `python -m src.summarize` 生成）。
> 图：`report/figures/task1/fig_*.pdf`（由 `python -m src.make_figures` 生成）。

## 1. 最终推荐配置（主方案）

| 项 | 内容 |
|---|---|
| exp_id | `20261221-2050_e2_dinov2_vitb14_kmeans` |
| 特征 | DINOv2 ViT-B/14（timm `vit_base_patch14_dinov2.lvd142m`，LVD-142M 自监督预训练，85.7M 参数，224×224 输入，768 维全局特征，权重冻结、未做任何微调） |
| 预处理 | L2 归一化 |
| 聚类 | KMeans（k-means++，n_init=20，max_iter=300，K=6） |
| 种子 | 0–9 共 10 个 |
| **ACC / NMI / ARI** | **1.0000 / 1.0000 / 1.0000**（10 seeds，std 均为 0） |
| Silhouette（cosine，在 768 维 L2 特征上） | 0.9088 |
| Calinski–Harabasz / Davies–Bouldin | 1100.9 / 0.5162 |
| stability（跨 seed 两两 ARI 均值） | 1.0000 |
| 耗时（特征已缓存） | 总 2.53 s，其中聚类 1.85 s（10 seeds，CPU） |

- **内部指标最优变体**：`20261221-2051_e4_dinov2_pca64_l2_kmeans`（L2→PCA64→L2→KMeans，64 维）：ACC/NMI/ARI 1.0000，Silhouette **0.9328**，CH 1502.4，DB 0.4460，stability 1.0。
  等价配置 `20261221-2050_e3_dinov2_gmm_full_pca64_nowhiten`（GMM-full）得到同一划分与同一内部指标。
- **基线对比**：E0 像素基线 `20261221-2049_e0_pixel32_l2_kmeans`（32×32 RGB，3072 维，L2，KMeans）ACC/NMI/ARI 1.0000，Silhouette 0.6138（欧氏）、CH 1126.5、DB 0.7227 —— **像素基线也已饱和（ACC 1.0）**，见 §3 结论 1。
- 内部指标最高的是 `20261221-2050_e1_lbp_kmeans`（LBP 40 维，Silhouette 0.9384，CH 7620.3，DB 0.3231，ACC 1.0）。

## 2. 指标总表

### 2.1 E0–E2 特征对比（KMeans，10 seeds）

| exp_id | 特征 | 维度 | ACC | NMI | ARI | Silhouette | CH | DB |
|---|---|---|---|---|---|---|---|---|
| `20261221-2049_e0_pixel32_l2_kmeans` | 32×32 RGB 像素，L2 | 3072 | 1.0000 | 1.0000 | 1.0000 | 0.6138 † | 1126.5 | 0.7227 |
| `20261221-2050_e0_pixel32_pca50_kmeans` | 32×32 RGB，Std→PCA50→L2 | 50 | 1.0000 | 1.0000 | 1.0000 | 0.8332 | 900.0 | 0.6423 |
| `20261221-2050_e1_colorhist_kmeans` | 颜色直方图 RGB+HSV+Lab，L2 | 288 | 1.0000 | 1.0000 | 1.0000 | 0.8873 | 1237.8 | 0.5089 |
| `20261221-2050_e1_gabor_kmeans` | Gabor 响应统计，Std→L2 | 48 | 1.0000 | 1.0000 | 1.0000 | 0.9083 | 2547.0 | 0.4240 |
| `20261221-2050_e1_glcm_kmeans` | GLCM 统计，Std→L2 | 18 | 0.9267 | 0.9262 | 0.8651 | 0.8684 | 4324.9 | 0.3972 |
| `20261221-2050_e1_handcrafted_kmeans` | 五种手工特征拼接，Std→L2 | 1690 | 1.0000 | 1.0000 | 1.0000 | 0.7865 | 508.0 | 0.7970 |
| `20261221-2050_e1_hog_kmeans` | HOG，L2 | 1296 | 1.0000 | 1.0000 | 1.0000 | 0.7614 | 746.7 | 0.7575 |
| `20261221-2050_e1_lbp_kmeans` | 均匀 LBP（2×2 网格），L2 | 40 | 1.0000 | 1.0000 | 1.0000 | 0.9384 | 7620.3 | 0.3231 |
| `20261221-2050_e2_clip_vitb16_kmeans` | CLIP ViT-B/16（openai），L2 | 768 | 1.0000 | 1.0000 | 1.0000 | 0.8626 | 758.5 | 0.5930 |
| `20261221-2050_e2_convnext_tiny_kmeans` | ConvNeXt-Tiny（in12k_ft_in1k），L2 | 768 | 1.0000 | 1.0000 | 1.0000 | 0.8805 | 796.0 | 0.6051 |
| `20261221-2050_e2_dinov2_vitb14_kmeans` | DINOv2 ViT-B/14（lvd142m），L2 | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 |
| `20261221-2050_e2_dinov2_vits14_kmeans` | DINOv2 ViT-S/14（lvd142m），L2 | 384 | 1.0000 | 1.0000 | 1.0000 | 0.9168 | 1286.4 | 0.4668 |
| `20261221-2050_e2_resnet50_kmeans` | ResNet-50（a1_in1k），L2 | 2048 | 1.0000 | 1.0000 | 1.0000 | 0.8778 | 866.1 | 0.5766 |
| `20261221-2050_e2_vit_b16_kmeans` | ViT-B/16（augreg_in21k_ft_in1k），L2 | 768 | 1.0000 | 1.0000 | 1.0000 | 0.8990 | 1021.2 | 0.5078 |

† 仅 e0_pixel32_l2_kmeans 的 Silhouette 用欧氏距离（`silhouette_metric=euclidean`），其余均为 L2 归一化特征上的 cosine 距离。
全部 14 个配置 stability_ari = 1.0（10 seeds 划分完全一致，std 均为 0）。

### 2.2 E3 聚类算法对比（特征固定 DINOv2 ViT-B/14 + L2，768 维）

| exp_id | 算法（超参） | seeds | ACC | NMI | ARI | Silhouette | stability |
|---|---|---|---|---|---|---|---|
| `20261221-2050_e2_dinov2_vitb14_kmeans` | KMeans（k-means++，n_init=20，max_iter=300） | 10 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1.0000 |
| `20261221-2050_e3_dinov2_gmm_diag` | GMM 对角协方差（n_init=5，max_iter=200） | 10 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1.0000 |
| `20261221-2050_e3_dinov2_gmm_full_pca64_nowhiten` | GMM full 协方差（L2→PCA64→L2，n_init=5） | 10 | 1.0000 | 1.0000 | 1.0000 | 0.9328 | 1.0000 |
| `20261221-2050_e3_dinov2_gmm_full_pca64` | GMM full 协方差（L2→PCA 白化 64，n_init=5） | 10 | 0.5913±0.1022 | 0.6946±0.0767 | 0.4620±0.1227 | 0.0683±0.0099 | 0.3129 |
| `20261221-2050_e3_dinov2_agglomerative_ward` | 层次聚类 Ward / 欧氏（确定性） | 1 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | n/a |
| `20261221-2050_e3_dinov2_agglomerative_average_cosine` | 层次聚类 average / cosine（确定性） | 1 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | n/a |
| `20261221-2050_e3_dinov2_spectral_rbf` | 谱聚类 RBF（γ=median heuristic），kmeans 指派 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1.0000 |
| `20261221-2050_e3_dinov2_spectral_nn` | 谱聚类 kNN（k=15），kmeans 指派 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1.0000 |
| `20261221-2050_e3_dinov2_overcluster18_ward_merge` | 过聚类 KMeans K=18 → 质心 Ward 合并到 6 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1.0000 |

### 2.3 E4 消融（DINOv2 ViT-B/14，KMeans，10 seeds）

| exp_id | 预处理 / 融合 | 维度 | ACC | Silhouette | CH | DB |
|---|---|---|---|---|---|---|
| `20261221-2050_e2_dinov2_vitb14_kmeans` | **基线：L2** | 768 | 1.0000 | 0.9088 | 1100.9 | 0.5162 |
| `20261221-2051_e4_dinov2_nol2_kmeans` | 不归一化（欧氏） | 768 | 1.0000 | 0.7113 † | 1111.0 | 0.5146 |
| `20261221-2051_e4_dinov2_center_l2_kmeans` | Center→L2 | 768 | 1.0000 | 0.9098 | 1090.9 | 0.5171 |
| `20261221-2051_e4_dinov2_pca64_l2_kmeans` | L2→PCA64→L2 | 64 | 1.0000 | **0.9328** | 1502.4 | 0.4460 |
| `20261221-2051_e4_dinov2_pca128_l2_kmeans` | L2→PCA128→L2 | 128 | 1.0000 | 0.9204 | 1251.5 | 0.4867 |
| `20261221-2051_e4_dinov2_pca64_whiten_kmeans` | L2→PCA 白化 64 | 64 | 0.6172±0.0761 | 0.0725±0.0060 | 8.7 | 4.8582 |
| `20261221-2051_e4_dinov2_pca128_whiten_kmeans` | L2→PCA 白化 128 | 128 | 0.4345±0.0441 | 0.0188±0.0026 | 3.7 | 6.8423 |
| `20261221-2051_e4_fusion_dinov2_clip_l2_kmeans` | L2(DINOv2)⊕L2(CLIP) | 1536 | 1.0000 | 0.8986 | 962.5 | 0.5356 |
| `20261221-2051_e4_fusion_dinov2_resnet50_l2_kmeans` | L2(DINOv2)⊕L2(ResNet-50) | 2816 | 1.0000 | 0.8968 | 980.4 | 0.5418 |
| `20261221-2051_e4_fusion_dinov2_clip_pca128_whiten_kmeans` | L2(DINOv2)⊕L2(CLIP)→PCA 白化 128 | 128 | 0.3860±0.0500 | 0.0167±0.0057 | 3.6 | 6.4800 |

（失败配置的 NMI/ARI 见 `metrics.json`：gmm_full_pca64 0.6946±0.0767 / 0.4620±0.1227；pca64_whiten 0.6966±0.0686 / 0.4646±0.0925；pca128_whiten 0.3616±0.0485 / 0.1458±0.0677；fusion pca128_whiten 0.3459±0.0544 / 0.1240±0.0239。）

## 3. 结论与讨论要点

1. **任务被饱和**：31 个配置中 29 个 ACC = NMI = ARI = 1.000，包括最弱的 32×32 像素基线（Silhouette 0.6138）。本数据 6 类差异体现在颜色、纹理、形状多个层面，区分度极大。因此报告不能只靠 ACC 论证特征/算法的优劣，改用无监督内部指标 + 稳定性 + 维度/耗时区分。
2. **特征对比**（E0–E2）：深度特征里 DINOv2 家族最优（ViT-S/14 0.9168 > ViT-B/14 0.9088 > ViT-B/16 0.8990 > ConvNeXt-Tiny 0.8805 > ResNet-50 0.8778 > CLIP 0.8626）；手工特征里低维 LBP（40 维，0.9384）和 Gabor（48 维，0.9083）、颜色直方图（288 维，0.8873）簇结构很紧凑，HOG（0.7614）与全拼接（0.7865）更松散；GLCM 是唯一没满分的特征（ACC 0.9267，44 张 pill 混入 bottle 簇、56 张 pill 单独成簇；瓶口与药片都光滑，18 维全局灰度共生统计缺空间信息）。
3. **算法对比**（E3）：KMeans、GMM-diag、GMM-full(PCA64→L2)、Ward、average/cosine、Spectral-RBF（γ=median）、Spectral-kNN(15)、过聚类 K=18+Ward 合并 —— 全部得到同一划分（ACC 1.0，Silhouette 0.9088，stability 1.0）。按"简单、快、稳定"选 KMeans 为主算法。唯一失败是白化 PCA64 上的 GMM-full（ACC 0.5913±0.1022，Silhouette 0.0683，stability 0.31）——对照 E4 同白化特征 KMeans（0.6172±0.0761）可见罪魁是白化（放大低方差噪声方向），不是 GMM。
4. **消融**（E4）：去 L2 归一化 ACC 仍 1.0 但 Silhouette 掉到 0.7113 → L2 归一化对内部指标关键；Center+L2 0.9098；**PCA64+L2 达 0.9328（最高内部指标，768→64 维）**；白化崩溃（0.6172 / 0.4345）；特征融合（+CLIP 0.8986，+ResNet-50 0.8968）略低于单特征，维数翻倍不划算；融合后白化同样崩溃（0.3860）。
5. **最终划分**：主方案混淆矩阵对角线全 100（无错分），Hungarian 映射 C0→pill, C1→transistor, C2→leather, C3→bottle, C4→tile, C5→cable；t-SNE 图 6 个孤立岛，左右（预测簇 / 真实类）完全一致。
6. **无泄漏声明**：标签只在聚类结束后用于评估；主方案由文献先验预先确定（DINOv2 自监督特征 + KMeans），内部指标均无监督；所有特征/预处理/算法/超参未用 ACC 挑选。

## 4. 图与生成命令

在 `tasks/task1-cluster/` 目录（`.venv` 内）执行：

```powershell
.\.venv\Scripts\python.exe -m src.summarize     # → figures/summary_table.{md,csv}
.\.venv\Scripts\python.exe -m src.make_figures  # → report/figures/task1/*.pdf（默认 --final-config e2_dinov2_vitb14_kmeans）
```

| 文件 | 内容 |
|---|---|
| `report/figures/task1/fig_feature_comparison.pdf` | E0/E1/E2 特征对比（ACC/NMI/ARI 三面板横向条形图，按 E0/E1/E2 着色） |
| `report/figures/task1/fig_algorithm_comparison.pdf` | E3 算法对比（ACC/NMI/ARI，含失败的白化 GMM-full） |
| `report/figures/task1/fig_ablation.pdf` | E4 消融（ACC 与 Silhouette） |
| `report/figures/task1/fig_confusion_matrix.pdf` | 主方案混淆矩阵（行按 Hungarian 匹配类别重排，对角线 100） |
| `report/figures/task1/fig_tsne.pdf` | DINOv2 ViT-B/14 L2 特征的 t-SNE 双面板（左预测簇、右真实类，颜色按类对齐） |

## 5. 复现

```powershell
# 在 tasks/task1-cluster 下（环境见 README）
.\.venv\Scripts\python.exe -m src.run --config configs\e2_dinov2_vitb14_kmeans.yaml
.\.venv\Scripts\python.exe -m src.run_batch "*.yaml"          # 全量 31 个配置
.\.venv\Scripts\python.exe -m src.summarize
.\.venv\Scripts\python.exe -m src.make_figures
```