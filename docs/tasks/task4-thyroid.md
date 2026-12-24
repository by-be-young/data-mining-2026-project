# 任务 4 上下文包：无监督疾病判断

| 项 | 内容 |
|---|---|
| 分值 | 25 分（4.0 形式化 5 / 4.1 方法选择与理由 5 / 4.2 模型实现与训练 10 / 4.3 评估 5） |
| Owner | 林绍宁（@Derawaze） |
| 工作目录 | `tasks/task4-thyroid/` |
| 分支 | `task4-thyroid`（已并入 `main`，PR #3） |
| 当前状态 | DONE（见 `docs/status.md`）；实验 `20261221-2123_thyroid` |
| 数据 | `data/raw/DM_2026_Dataset/thyroid/`（来源 `thyroid.zip`） |

> 开工前先读：`AGENTS.md`、`docs/data.md` 第 6 节、`docs/experiment-protocol.md` 第 2 节任务 4。

## 1. 任务目标与形式化

无监督疾病判断（单类异常检测）：只用正常样本训练，判断测试样本是否患病。

- 训练集：\(D_{train} = \{x_i\}_{i=1}^{1839} \subset \mathbb{R}^6\)，全部为正常样本（无标签列）。
- 测试集：\(D_{test} = \{x_j, y_j\}_{j=1}^{1933}\)，\(y_j \in \{0,1\}\)（1839 正常 + 94 患病），`label` 仅用于最终评估。
- 学习异常分数 \(s(x)\)（越大越异常）与判定规则 \(\hat{y} = \mathbb{1}[s(x) > \tau]\)。
- 核心思想（题目提示）：学习训练集中正常样本的规律，与正常规律不同的即为异常点。可按"正常区域距离 / 密度 / 边界 / 重构误差"来设计。
- 报告 4.0 写清：只给正常样本的无监督设定、符号、异常分数定义、阈值规则与评价指标。

## 2. 数据事实（详见 `docs/data.md`）

- `train-set.csv`：1,839 行 × 6 列（`feature_1` … `feature_6`），无 label；特征近似标准化（均值≈0，std≈1）。
- `test-set.csv`：1,933 行 × 7 列（6 特征 + `label`）；`label=0.0` 共 1,839 个，`label=1.0` 共 94 个（阳性率 4.86%）。
- 数据质量/特点（建模与报告都要考虑）：
  - 测试集 `feature_2` 有极端值（max 22.537 vs 训练集 max 3.143），说明测试分布与训练分布存在偏移/异常样本；预处理与距离计算需考虑鲁棒性（如仅用训练集统计做标准化、RobustScaler、截尾等，均须写入配置）；
  - 训练集也存在长尾（如 feature_2 min≈-0.204，其他特征有到 11–15 的极值），需在报告中分析；
  - 测试集正常样本中有 56 行与训练集某些行完全重复（保留原样，不删除；可作为分析点）。

## 3. 允许与禁止

**允许**

- 基于训练集正常样本的无监督方法：统计距离、密度估计、单类分类边界、重构误差、集成等。
- 仅用训练集进行拟合、特征缩放、超参选择与阈值选择（阈值可基于训练分数分位数、稳健统计、或对训练正常样本的合成扰动/内部交叉验证）。
- 使用测试集**输入特征**做最终推理（前向打分）；若考虑直方图/可视化分析，仅作描述性分析，不可用于调参。

**禁止**

- 使用 `test-set.csv` 的 `label`（或由其派生的任何信息）进行训练、特征选择、模型选择、阈值选择、早停。
- 用测试集特征拟合标准化器/协方差/PCA/自编码器等（只能 fit 在训练集上）。
- 覆盖/删除测试样本或修改原始数据；把测试标签泄漏进模型输出。

## 4. 推荐技术路线（4.1/4.2）

建议至少实现并比较 4–5 种不同思路（覆盖不同"正常规律"假设）：

| 类型 | 方法 | 直觉 |
|---|---|---|
| 距离/统计 | **Mahalanobis 距离**（训练集均值/协方差，必要时正则化/robust covariance） | 以正常分布椭球距离衡量异常 |
| 密度 | **GMM**（不同协方差类型/成分数）、KDE | 低密度区域为异常 |
| 单类边界 | **One-Class SVM**（RBF 核，nu/gamma 调参）、SVDD | 学习包住正常样本的边界 |
| 树/近邻 | **Isolation Forest**、LOF | 易被孤立 / 局部密度低为异常 |
| 重构 | PCA 重构误差、AutoEncoder 重构误差（MLP AE） | 正常样本重构误差小 |
| 进阶/集成 | 多方法分数标准化融合、鲁棒预处理、Deep SVDD（可选） | 提升稳定性与泛化 |

- 预处理：仅用训练集 fit 的 StandardScaler / RobustScaler；处理长尾可尝试对数变换等（消融并报告）。
- 超参：只用训练集（可对正常样本做内部验证，例如留出部分正常样本 + 对正常分布做可控扰动生成伪异常，或基于训练分数分位数）选择；**不得用测试标签**。
- 阈值规则示例：取训练集异常分数的 95% / 97.5% / 99% 分位数；或训练集内伪异常验证选 F1；固定后应用到测试集，写入 `config.json` 与 `metrics.json`。

## 5. 评估（4.3）

- 必报指标：**AUROC**、**AUPRC（AP）**、**F1**、Precision、Recall、Accuracy、混淆矩阵（TP/FP/TN/FN）。
- 必报背景：阳性率 4.86%（94/1933）；全判正常 Accuracy = 95.1%，因此**不能只报 Accuracy**，以 AUROC/AUPRC/F1 为主。
- 阈值分析：主结果使用训练集确定的固定阈值；若额外报告"测试集最优阈值下的 F1"，必须明确标注为 post-hoc oracle 分析，仅用于讨论上限，不作为主结果。
- 建议可视化：异常分数分布（正常 vs 患病）、不同方法 ROC/PR 对比、特征分布箱线图/散点图（展示极端值）。
- 随机方法 ≥ 3 seeds（Isolation Forest、AE 等）报 mean ± std。
- 结果文件：`metrics.json` 含 `auroc`, `auprc`, `f1`, `precision`, `recall`, `accuracy`, `confusion_matrix`, `threshold`, `threshold_rule`；`predictions.csv` 含 `row_id, score, pred, label`。

## 6. 最小实验矩阵

| exp | 方法 | 预处理 | 目的 |
|---|---|---|---|
| E0 | Mahalanobis | 训练集统计（raw / standard） | 最简统计基线 |
| E1 | One-Class SVM | 训练集 StandardScaler / RobustScaler | 单类边界 |
| E2 | Isolation Forest / LOF | 同上 | 树/近邻类 |
| E3 | GMM / KDE | 同上 | 密度类 |
| E4 | PCA 或 AutoEncoder 重构误差 | 同上 | 重构类 |
| E5 | 集成 / 超参或阈值消融 | 最佳 | 进阶分析 |

各方法使用同一套阈值协议（例如训练分数 97.5% 分位）以保证公平对比，并同时报阈值无关指标（AUROC/AUPRC）。

## 7. 交付物与验收清单

- [ ] `tasks/task4-thyroid/README.md`：环境、数据前置、一键运行、预期耗时
- [ ] 代码与配置（固定 seed）
- [ ] `results/<exp_id>/config.json`、`metrics.json`（auroc/auprc/f1 等必报）、`run.log`、`predictions.csv`
- [ ] 实验日志表更新（≥ E0–E5）
- [ ] 最终图（分数分布、ROC/PR 或指标对比、特征分布）放 `report/figures/task4/`
- [ ] `tasks/task4-thyroid/report_assets/summary.md`
- [ ] `report/sections/task4.tex` 初稿（按 4.0–4.3 组织）
- [ ] 更新 `docs/status.md`
- [ ] 交叉复核（吴昌骏）通过

## 8. 常见坑

- 用测试 `label` 挑模型/调阈值/选特征（严重违规，结果作废）。
- 只报 Accuracy（全判正常即 95.1%）；忽略 AUPRC 与阳性率。
- 用测试集特征 fit 标准化器/协方差（转导泄漏）；测试集 `feature_2` 极端值会污染统计量。
- 默认特征"已标准化"就直接用测试集统计，造成协变量偏移下的误判。
- 忽略 `feature_2` 极端值对 Mahalanobis/GMM 的破坏（协方差病态或数值溢出），可用正则化/鲁棒缩放并做消融。
- 阈值选择规则与最终阈值没有记录，导致结果不可复现。

## 9. AI Agent 起步提示

> 1) 读 `AGENTS.md` → 本文件 → `docs/experiment-protocol.md`。
> 2) 确认 `data/raw/DM_2026_Dataset/thyroid/train-set.csv`（1,839 行）与 `test-set.csv`（1,933 行）存在且列名一致；不存在则停下告知用户，**不要伪造数据/结果**。
> 3) 在 `tasks/task4-thyroid/` 内先实现 E0（Mahalanobis）与 E1（One-Class SVM），阈值只用训练集分数确定，写出 `metrics.json`，更新 README 与 `docs/status.md`，开 PR 请吴昌骏 Review。
> 4) 只改 `tasks/task4-thyroid/`、`report/sections/task4.*`、`report/figures/task4/`；读取 `test-set.csv` 时不得把 `label` 列传入模型。