# 任务 1 上下文包：图像无监督聚类

| 项 | 内容 |
|---|---|
| 分值 | 25 分（1.0 形式化 5 / 1.1 图像特征 5 / 1.2 聚类算法 10 / 1.3 评估 5） |
| Owner | 吴昌骏（@by-be-young） |
| 工作目录 | `tasks/task1-cluster/` |
| 分支 | `task1-cluster`（已并入 `main`，PR #1） |
| 当前状态 | DONE（见 `docs/status.md`）；主方案 `20261221-2050_e2_dinov2_vitb14_kmeans` |
| 数据 | `data/raw/DM_2026_Dataset/Cluster/`（来源 `Cluster.zip`） |

> 开工前先读：`AGENTS.md`、`docs/data.md` 第 3 节、`docs/experiment-protocol.md` 第 2 节任务 1。

## 1. 任务目标与形式化

对 600 张未标注图像做无监督聚类，分成 6 个簇，使簇结构与真实类别（bottle、cable、leather、pill、tile、transistor）尽可能一致。

- 输入：图像集合 \(X = \{x_1, \dots, x_{600}\}\)，每张图像经特征提取得到表示 \(z_i = \phi(x_i)\)。
- 输出：簇分配 \(c_i \in \{1,\dots,K\}\)，\(K=6\)（任务给定）。
- 优化直觉：簇内相似度高、簇间分离度大；不依赖任何标签。
- 评估：聚类结束后，用 Hungarian 算法求簇标号到真实类别的最优一一映射，再算 ACC；同时报 NMI、ARI 等不依赖映射的指标。
- 报告 1.0 需要写清：输入/输出、特征空间与距离度量、目标函数、评价指标定义。

## 2. 数据事实（详见 `docs/data.md`）

- 600 张 PNG（`001.png`–`600.png`），6 类 × 100 张，类别与文件名无顺序关系（以 `cluster_labels.json` 为准，但仅用于评估）。
- 分辨率不统一：cable / leather / transistor 为 1024×1024；bottle 900×900；tile 840×840；pill 800×800。
- 标签文件：`Cluster/cluster_labels.json`，格式 `{"001.png": "transistor", ...}`，600 条。

## 3. 允许与禁止

**允许**

- 任意图像预处理（缩放/裁剪/归一化/增强）与特征表示：颜色、纹理、形状、局部特征、预训练深度网络特征、自监督特征。
- 使用公开预训练权重（须记录模型名、权重版本、来源；禁止用本任务标签做有监督微调或模型选择）。
- 任意无监督聚类算法与无监督降维（PCA、白化、t-SNE/UMAP 仅作可视化）。

**禁止**

- 在聚类过程、特征选择、超参选择中使用 `cluster_labels.json`（包括用 ACC 挑特征/挑 K/挑模型）。
- 把标签信息以任何形式泄漏进特征（例如按标签分目录训练）。
- 伪造或手工调整聚类结果。

> 说明：用无监督内部指标（Silhouette、CH 等）或先验知识（如"图像尺寸按类别不同"可作为探索性观察写进报告，但不要用文件名/分辨率的类别对应关系作弊式构造特征——如使用图像分辨率作为特征，需在报告披露并做消融；建议主方法基于图像内容特征）。

## 4. 推荐技术路线（从基线到进阶）

### 4.1 预处理

- 统一 resize（如 224×224 或 256×256），保持/忽略纵横比需固定并在报告说明；RGB 归一化（ImageNet 均值方差或 [0,1]）。
- 保留原始分辨率分支做对比（可选）。

### 4.2 图像特征（评分点 1.1）

- **A. 经典手工特征**：颜色直方图（RGB/HSV/Lab，分通道分箱 + L2 归一化）、HOG、LBP、GLCM 纹理统计、Gabor 滤波响应、SIFT/ORB + BoVW/Fisher Vector、GIST 等；可做特征拼接。
- **B. 预训练深度特征（推荐作为主特征）**：torchvision 的 ResNet / EfficientNet / ConvNeXt / ViT，或 DINOv2 / CLIP 图像编码器的全局池化特征；L2 归一化后可选 PCA 降维/白化。
- **C. 自监督特征（可选）**：在 600 张图上训练自编码器 / SimCLR 等；时间有限可只做小规模对比。
- **D. 特征融合**：经典 + 深度特征标准化后拼接，做消融。
- 需要对比并解释：为什么这种特征适合 6 类图像（颜色/纹理/形状哪类信息起作用）。

### 4.3 聚类算法（评分点 1.2）

- **KMeans**（`n_init≥20`，在 L2 归一化特征上效果通常较好；球形簇假设）。
- **Gaussian Mixture**（full / diag covariance，EM，多初始化）。
- **Agglomerative Clustering**（ward / average，cosine/euclidean）。
- **Spectral Clustering**（RBF 核，n_neighbors 调参需谨慎，600 样本规模可行）。
- 可选：过聚类（如 K=12–20）+ 层次合并；聚类集成；DBSCAN/HDBSCAN（探索性，说明密度不均时不合适的原因）。
- 至少比较 3 种算法，结合簇形状、特征空间几何、复杂度与稳定性论证选型。

### 4.4 评估（评分点 1.3）

- 必报：ACC（Hungarian 最优匹配）、NMI、ARI。
- 建议：Silhouette（注明用哪种特征空间与距离）、Calinski-Harabasz、Davies-Bouldin；每类样本落入各簇的混淆矩阵；t-SNE/UMAP 可视化（仅展示用，不用于聚类评测）。
- 随机性算法 ≥ 10 seeds 报 mean ± std；确定性算法注明。
- 建议做错误分析：哪些类别易混（例如 pill/bottle 的形状或颜色接近？用混淆矩阵说明）。

## 5. 最小实验矩阵

| exp | 特征 | 聚类 | 目的 |
|---|---|---|---|
| E0 | 原始像素 / PCA | KMeans | 最弱基线，证明特征处理必要性 |
| E1 | 经典手工特征 | KMeans | 对应 1.1 特征对比 |
| E2 | 预训练深度特征 | KMeans | 主基线 |
| E3 | 最佳特征 | KMeans / GMM / Agglomerative / Spectral | 对应 1.2 算法选型对比 |
| E4 | 特征融合 / PCA 白化 / 归一化等消融 | 最佳 | 进阶分析 |

每个实验拆成独立配置与 `results/<exp_id>/`，不要覆盖。

## 6. 交付物与验收清单

- [ ] `tasks/task1-cluster/README.md` 顶部补齐：环境安装、数据前置、一键运行命令、预期耗时
- [ ] 代码与配置可复现（固定 seed；脚本入口清晰）
- [ ] `results/<exp_id>/config.json`、`metrics.json`（含 acc/nmi/ari/silhouette）、`run.log`
- [ ] 实验日志表更新（≥ E0–E4）
- [ ] 最终图（混淆矩阵、指标对比、t-SNE/UMAP）放入 `report/figures/task1/`，并记录生成命令
- [ ] `tasks/task1-cluster/report_assets/summary.md`：最佳 exp_id、指标表、方法要点、结论
- [ ] `report/sections/task1.tex` 初稿（按 1.0–1.3 评分点组织）
- [ ] 更新 `docs/status.md`
- [ ] 交叉复核（林绍宁）通过

## 7. 常见坑

- 图像尺寸不一直接 `np.stack` 报错；先统一预处理。
- 高维未归一化特征主导欧氏距离：先 L2 归一化 / 标准化 / 白化。
- 用标签选特征或选 K（泄漏，直接违反协议）。
- 只报一个 seed 或只报 ACC；NMI/ARI 与 ACC 容易给出不同故事，三者都要报。
- t-SNE 图好看不等于聚类好——t-SNE 仅作可视化，不用于评估。

## 8. AI Agent 起步提示

> 1) 读 `AGENTS.md` → 本文件 → `docs/experiment-protocol.md`。
> 2) 确认 `data/raw/DM_2026_Dataset/Cluster/dataset/` 与 `cluster_labels.json` 存在；不存在则停下并告知用户需要先解压数据，**不要生成假数据或假结果**。
> 3) 在 `tasks/task1-cluster/` 内按 `docs/architecture.md` 第 3 节结构实现 E0 基线并写出 `metrics.json`，更新任务 README 与 `docs/status.md`，开 PR 请林绍宁 Review。
> 4) 只改 `tasks/task1-cluster/`、`report/sections/task1.*`、`report/figures/task1/`；不要动其他任务目录。