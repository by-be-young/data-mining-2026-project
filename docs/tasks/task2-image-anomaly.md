# 任务 2 上下文包：图像异常检测

| 项 | 内容 |
|---|---|
| 分值 | 25 分（2.0 形式化 5 / 2.1 图像特征 5 / 2.2 模型与设计思想 10 / 2.3 评估 5） |
| Owner | 吴昌骏（@by-be-young） |
| 工作目录 | `tasks/task2-image-anomaly/` |
| 分支 | `task2-image-anomaly`（已并入 `main`，PR #4） |
| 当前状态 | DONE（见 `docs/status.md`）；主方案 `20261222-1634_e2_dinov2_vits14_logreg` |
| 数据 | `data/raw/DM_2026_Dataset/Image_Anomaly_Detection/`（来源 `Image_Anomaly_Detection.zip`） |

> 开工前先读：`AGENTS.md`、`docs/data.md` 第 4 节、`docs/experiment-protocol.md` 第 2 节任务 2。

## 1. 任务目标与形式化

对 `hazelnut`、`zipper` 两个类别的工业图像做**图像级**异常检测：正常（good）vs 异常（bad）。

- 输入：图像 \(x\)，输出：异常分数 \(s(x)\) 与二值判定 \(\hat{y} = \mathbb{1}[s(x) > \tau]\)。
- 训练集：每类 200 张 good + 50 张 bad（共 500 张，标签来自 `train/good`、`train/bad` 子目录）。
- 测试集：102 张（hazelnut 55 = 40 good + 15 bad；zipper 47 = 32 good + 15 bad），标签在 `image_anomaly_labels.json`，**只用于最终评估**。
- 报告 2.0 要写清：异常定义（图像级）、输入输出、训练/测试设定、是否有监督（单类/有监督二分类）以及选择理由。

## 2. 数据事实（详见 `docs/data.md`）

- 全部图像 1024×1024 PNG；共 602 张（train 500 + test 102）。
- 目录：
  - `hazelnut/train/good/`（200）、`hazelnut/train/bad/`（50）、`hazelnut/test/`（55）
  - `zipper/train/good/`（200）、`zipper/train/bad/`（50）、`zipper/test/`（47）
- 测试标签 JSON：`{"hazelnut/test/001.png": {"original_category": "hazelnut", "label": "good"}, ...}`，仅 test 条目。
- 数据观察（请自行看图确认并写入报告）：hazelnut 的异常多为表面破损/孔洞/裂纹；zipper 的异常常出现在边缘布料或拉链齿附近。两个类别外观差异大，建议按类别分别建模与评估。

## 3. 允许与禁止

**允许**

- 两种范式均可，也可都做对比：
  1. **无监督 / 单类异常检测**：只用 `train/good` 建模正常分布（One-Class SVM、Isolation Forest、LOF、PCA/AE 重构误差、PaDiM/PatchCore 风格特征距离等）；
  2. **有监督二分类**：使用 `train/good` + `train/bad` 训练（预训练特征 + 线性/SVM/树模型、微调 CNN 等）。
- 预训练权重（记录模型名/版本）；数据增强（旋转、翻转、裁剪、颜色抖动等）。
- 在训练集内部做验证切分（分层 hold-out 或 K 折）选择模型、超参、阈值。

**禁止**

- 用 `image_anomaly_labels.json`（测试标签）做训练、阈值选择、超参选择、模型选择或早停。
- 把测试图像加入训练/自监督训练（测试集只能做最终推理）。
- 修改原始数据或标签文件。

## 4. 推荐技术路线

### 4.1 预处理与特征（2.1）

- Resize（如 224×224 / 256×256）或保留 1024 做 patch 切分；标准化（ImageNet 统计或数据集统计只用 train-good）。
- **经典特征**：颜色直方图、HOG、LBP、GLCM、边缘密度；适合纹理类缺陷（zipper）对比。
- **预训练深度特征**：ResNet / EfficientNet / WideResNet / ViT / DINOv2 的全局 embedding；或 patch 级特征（把图像切 patch / 用中间层特征图），对局部小缺陷更敏感。
- **异常分数**：分类器概率 / 特征空间到正常分布的距离（Mahalanobis、kNN、PCA 重构）等。
- 注意：若微调深度网络，训练/验证划分要固定、记录 epoch 与早停依据（仅验证集）。

### 4.2 模型（2.2）

至少实现并比较以下中的 3 类（推荐）：

- **单类/无监督基线**：`train/good` 上训练 One-Class SVM（RBF，特征标准化）、Isolation Forest、LOF；PCA 重构误差（仅 good 拟合）。
- **特征距离型**：预训练 embedding + good-only 的 Mahalanobis / kNN 距离；patch 特征 + 最近邻距离（PaDiM/PatchCore 思想）。
- **有监督基线**：预训练 embedding + Logistic Regression / RBF-SVM / 梯度提升树 / MLP；可选轻量微调 CNN（ResNet18 等）。
- **融合/改进（可选）**：两类范式分数融合、类别专属模型、数据增强、test-time augmentation、阈值校准。
- 设计思想要能回答：为什么对这两类缺陷有效、计算成本如何、对少样本异常的鲁棒性如何。

### 4.3 验证与阈值（2.3）

- 从训练集划出验证集（分层，如每类 good/bad 80/20；或 5 折交叉验证）用于选模型、调参、选阈值；**测试集只评估最终一次**。
- 阈值选择规则需写入配置：验证集 F1 最大、Youden 指数、或 good 分数分位数（如 95%/99%）等；记录最终阈值。
- 多随机种子（≥3）报 mean ± std。

### 4.4 指标（必报）

- 阈值无关：**AUROC**、**AP（Average Precision）**（不平衡下更敏感；测试异常率 30/102 ≈ 29%）。
- 阈值相关：**F1**、Precision、Recall、Accuracy、混淆矩阵（TP/FP/TN/FN）。
- 分组：hazelnut、zipper 分别报告 + macro 平均。
- 测试集仅 102 张，指标波动大，报告时要说明样本量、不要过度解读；可做 bootstrap 95% CI（可选）。
- 可选可视化：异常分数分布（good vs bad）、错分样本网格图、patch 热力图（定性）。

## 5. 最小实验矩阵

| exp | 范式 | 特征 | 模型 | 目的 |
|---|---|---|---|---|
| E0 | 单类 | 经典特征（HOG/LBP/颜色） | One-Class SVM / IForest | 无监督基线 |
| E1 | 单类 | 预训练深度特征（good-only 统计） | Mahalanobis / kNN / PCA 重构 | 深度特征单类基线 |
| E2 | 有监督 | 预训练 embedding | Logistic/SVM/树模型 | 有监督基线 |
| E3 | 有监督 | 微调 CNN 或 patch 特征方法 | ResNet18 / PaDiM 风格 | 主方法对比 |
| E4 | 消融 | 最佳方案变体（增强/阈值/TTA/融合） | — | 进阶分析 |

每个 exp 独立目录与 `metrics.json`，不要覆盖已评估测试集的结果。

## 6. 交付物与验收清单

- [ ] `tasks/task2-image-anomaly/README.md`：环境、数据前置、一键运行、预期耗时
- [ ] 代码与配置（固定 seed）
- [ ] `results/<exp_id>/config.json`、`metrics.json`（必报字段齐全）、`run.log`、`predictions.csv`
- [ ] 实验日志表更新（≥ E0–E4）
- [ ] 最终图（分数分布、混淆矩阵、错分样例、类别对比）放 `report/figures/task2/`
- [ ] `tasks/task2-image-anomaly/report_assets/summary.md`
- [ ] `report/sections/task2.tex` 初稿（按 2.0–2.3 组织）
- [ ] 更新 `docs/status.md`
- [ ] 交叉复核（林绍宁）通过

## 7. 常见坑

- 用测试标签调阈值/挑模型 → 严重违规，结果作废。
- 只看 Accuracy：测试集类别不平衡时会被误导；以 AUROC/AP 为主，同时报 F1 与混淆矩阵。
- 两个类别合并训练/评估不分类别报告；类别差异大，务必分列 per-category + macro。
- 验证集与测试集分布不一致（如阈值按测试调）导致虚高。
- 图像读取通道/尺寸不一致（如灰度/带 alpha 的 PNG）导致 batch 报错。
- 忘记固定随机种子或未记录预训练权重版本。

## 8. AI Agent 起步提示

> 1) 读 `AGENTS.md` → 本文件 → `docs/experiment-protocol.md`。
> 2) 确认 `data/raw/DM_2026_Dataset/Image_Anomaly_Detection/` 存在且目录计数与 `docs/data.md` 一致；不存在则停下告知用户，**不要伪造数据/结果**。
> 3) 在 `tasks/task2-image-anomaly/` 内实现 E0/E1 基线，先跑通验证集与指标落盘，再开 PR。
> 4) 只改 `tasks/task2-image-anomaly/`、`report/sections/task2.*`、`report/figures/task2/`；测试标签只能在最终评估脚本中使用。