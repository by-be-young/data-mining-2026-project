# 实验与评测协议

> 适用于所有任务。目的：保证结果可信、可复现、可追溯，且不因测试集使用不当而失真。
> 若与课程原文冲突，以课程原文为准并在此更新（走 PR）。维护人：吴昌骏。

## 1. 通用原则

1. **测试集只做最终评估**：训练、特征选择、超参搜索、阈值选择、早停、模型融合权重都不得使用测试标签或测试反馈。
2. **一次配置一次评估**：配置在测试集评估前固定并记录到 `config.json`；评估后如需修改，新建 `exp_id` 并保留旧结果，不覆盖。
3. **可复现**：所有实验固定随机种子（至少覆盖模型初始化、数据划分、采样）；报告多次运行的均值 ± 标准差（随机性明显的实验建议 ≥ 3 seeds，聚类 ≥ 10 seeds）。
4. **数据划分写入配置**：划分方式、切分点/随机种子、样本数必须写进 `config.json` 与 `metrics.json`。
5. **结果可追溯**：报告/README 中每个数字必须标注来源 `exp_id`（或明确写"来自 `results/<exp_id>/metrics.json`"）。
6. **诚实记录**：失败实验、负面结果、异常现象同样记录进实验日志；不得只留"好看"的结果。
7. **探索性测试集分析要标记**：若在最终评估后利用测试标签做错误分析，只能用于分析/局限性讨论，需明确标注"post-hoc analysis"，并注明未用于调参。

## 2. 各任务评测口径

### 任务 1：图像无监督聚类

| 项 | 约定 |
|---|---|
| 输入 | 600 张图像，仅使用图像像素/特征；K = 6（任务给定） |
| 标签用途 | `cluster_labels.json` **只在聚类结束后**计算指标使用 |
| 禁止 | 用标签选特征、选 K、选超参、挑选预训练模型/训练早停 |
| 指标（必报） | **ACC（Hungarian 最优匹配）**、**NMI**、**ARI** |
| 指标（建议） | Silhouette（注明距离度量）、Calinski-Harabasz、Davies-Bouldin、每类簇分布（混淆矩阵） |
| 重复 | 随机聚类算法（如 KMeans）≥ 10 seeds，报 mean ± std；其余固定 seed 至少 3 seeds（若含随机性） |
| 图（建议） | t-SNE/UMAP 聚类可视化、混淆矩阵、不同特征/算法指标对比表 |
| 结果文件 | `results/<exp_id>/metrics.json`：`acc`, `nmi`, `ari`, `silhouette` 等；可选 `cluster_assignments.csv`（`filename, cluster`）与匹配后的 `label_mapping.json` |

> 报告需说明：特征如何提取、为何适合该数据；聚类算法为何合适；ACC 的标签匹配方式。若使用预训练模型，写明模型/权重版本，并强调未使用任何标签微调。

### 任务 2：图像异常检测

| 项 | 约定 |
|---|---|
| 输入 | 2 类（hazelnut / zipper）；训练集正常 200 + 异常 50 / 类；测试集 102 张（标签见 `image_anomaly_labels.json`） |
| 标签用途 | 训练集子目录标签（good/bad）可用于训练与**训练集内验证**；测试标签只在最终评估用一次 |
| 阈值/超参 | 在训练集内验证切分（如分层 5 折或 80/20）上选；测试集不得参与 |
| 指标（必报） | **AUROC**、**AP（Average Precision）**、**F1**、Precision、Recall、Accuracy、混淆矩阵（TP/FP/TN/FN） |
| 分组 | 每个类别单独报告 + 宏平均（macro）；说明阈值及选取方式 |
| 两种范式 | 若同时实现：(a) 仅用 good 训练的无监督/单类方法；(b) 使用 good+bad 的有监督方法；分开报告，不混为一谈 |
| 统计提醒 | 测试集仅 102 张（30 异常），指标方差大；报告样本数，避免过度解读小数点后两位；可附 bootstrap 置信区间（可选） |
| 结果文件 | `results/<exp_id>/metrics.json`：`auroc`, `ap`, `f1`, `precision`, `recall`, `accuracy`, `confusion_matrix`, `threshold`, `per_category`；`predictions.csv`：`path, score, pred, label` |

> 报告需说明：异常检测设定（单类 vs 有监督）、特征/模型设计思想、阈值选择依据。若无像素级掩码标注，不做像素级定位评估（可做定性热力图分析）。

### 任务 3：时间序列预测

| 项 | 约定 |
|---|---|
| 样本定义 | 输入窗口 = 过去 12 个时间点 × 全部 21 个指标（含历史 CO₂）；目标 = 下一时间点 `CO2 (ppm)` |
| 划分 | **按时间顺序**：训练 / 验证 / 测试；禁止随机打乱；切分点写入 `config.json`（建议 70/15/15 或 80/20，自行说明） |
| 预处理 | 时间戳解析、重复时间戳与 100 分钟缺口、`-9999` 哨兵值处理方式写入配置；标准化（StandardScaler 等）**只在训练段拟合**，再应用到验证/测试 |
| 窗口与缺口 | 窗口内输入或目标含缺失（哨兵）时：丢弃该窗口或插补（仅训练段统计），规则统一写入配置并在报告说明；不可让 `-9999` 进入训练或指标 |
| 指标（必报） | **RMSE (ppm)**、**MAE (ppm)**、**R²**；可选 MAPE 与误差分布 |
| 基线（必报） | ① 持续性基线（下一时刻 CO₂ = 当前时刻 CO₂）；② 线性模型（如 Ridge）；③ 主模型 |
| 禁止 | 使用未来信息（目标泄漏、全量数据标准化、随机划分导致窗口重叠泄漏） |
| 重复 | 非确定性模型 ≥ 3 seeds，报 mean ± std；确定性模型报单次结果并注明 |
| 结果文件 | `results/<exp_id>/metrics.json`：`rmse`, `mae`, `r2`, `n_test`, `split`；`predictions.csv`：`timestamp, y_true, y_pred`（测试段） |

> 报告需说明：滑动窗口构造、训练/测试划分、预处理（含异常时间戳与哨兵值处理）、模型设计思想、与持续性基线的对比、误差分析（如按时间段/浓度区间）。

### 任务 4：无监督疾病判断

| 项 | 约定 |
|---|---|
| 输入 | 训练集 1,839 行 × 6 特征（全部正常）；测试集 1,933 行（1,839 正常 + 94 患病） |
| 标签用途 | `train-set.csv` 无标签，仅用于拟合；`test-set.csv` 的 `label` **只用于最终指标计算** |
| 阈值/超参 | 只能基于训练集（分数分布、分位数、内部验证或对正常样本的合成扰动）确定；测试标签不得参与选阈值/选模型 |
| 指标（必报） | **AUROC**、**AUPRC（AP）**、**F1**、Precision、Recall、Accuracy、混淆矩阵 |
| 必报背景 | 阳性率 94 / 1933 = 4.86%；强调 Accuracy 无意义（全判正常即 95.1%），以 AUROC/AUPRC/F1 为主 |
| 阈值报告 | 明文给出阈值选择规则与最终阈值；如另报"测试集最优阈值 F1"，必须标注为 post-hoc 上限分析，不能当作主结果 |
| 数据特点分析 | 在报告中说明特征已近似标准化、测试集 `feature_2` 存在极端值/协变量偏移、包含 56 条与训练集重复的正常样本；说明是否做鲁棒预处理（只用训练集统计） |
| 结果文件 | `results/<exp_id>/metrics.json`：`auroc`, `auprc`, `f1`, `precision`, `recall`, `accuracy`, `confusion_matrix`, `threshold`, `threshold_rule`；`predictions.csv`：`row_id, score, pred, label` |

> 报告需说明：为何选择该无监督方法（与正常样本规律的关系：距离/密度/边界/重构）、阈值如何确定、异常分数分布与局限性。

### 拓展二：FinanceQA Agent（若启动）

严格遵循 `FinanceQA/TASK.md` 与 `evaluation_only/评测说明.md`，要点：

| 阶段 | 规则 |
|---|---|
| train（4 公司 37 题） | 可用问题、参考答案与评测反馈反复开发优化；不训练模型参数 |
| test（2 公司 19 题） | **先固定**代码、工具、prompt、Skill、初始 memory 与准备产物 → 自动一次完成全部 19 题 → 保存整批预测与真实工具日志 → 再运行 `evaluation_only/evaluate.py` 独立评测 |
| 禁止 | 用 test 参考答案或评分反馈设计方法；按 test 题号人工准备/修改 SQL；作答阶段读取 `evaluation_only/` 或评分输出 |
| 每题状态 | 同一初始 memory/准备产物开始，上一题状态不带入下一题 |
| 评测指标 | `support_percentage`（CORRECT_INFO / 全部题）、`incorrect_percentage`、`insufficient_percentage`、`per_company`、`average_support_percentage`、`api_failed`、`evaluation_complete` |
| 对比实验 | 基础方法 vs 改进方法使用**同一模型、题目、工具预算、停止条件、检查器配置**；分别记录预处理成本与逐题成本（token 用量、耗时） |
| 留存 | 预测、工具日志（真实调用/参数/结果/错误/耗时）、配置与依赖版本、prompt/Skill/memory 初始版本、模型用量、耗时、评分结果；首次正式结果不得覆盖 |
| 输出 | 放在 `tasks/extension-financeqa/`（如 `outputs/<exp>/`、`evaluation_outputs/<exp>/`），不手工修改结果文件 |

## 3. 结果记录清单（每次实验完成即检查）

- [ ] `tasks/<task>/configs/<配置>.yaml`（或 `results/<exp_id>/config.json`）完整记录超参、seed、划分
- [ ] `tasks/<task>/results/<exp_id>/metrics.json` 必报字段齐全，task/exp_id/seed/git_commit 正确
- [ ] `run.log` 记录运行命令、环境（Python/关键包版本）、耗时
- [ ] 预测/中间文件（如需复核）已保存且体积 < 5 MB
- [ ] 任务 README 实验日志表新增一行（含结论）
- [ ] `report_assets/summary.md` 在最佳结果更新时同步
- [ ] 测试集使用符合本协议（是否新增一次测试评估、是否调参）
- [ ] 不使用测试标签做过的任何操作（逐条确认）

## 4. 实验日志表模板（写入各任务 README）

| exp_id | 日期 | 方法 / 主要改动 | 验证集指标 | 测试集指标 | 结论 |
|---|---|---|---|---|---|
| 20261222-1000_baseline | 12-22 | 基线：… | — | — | 首次跑通 |

> 规则：测试集指标只能在最终评估后填写；同一 exp 的记录与 `metrics.json` 保持一致。若使用多 seed，写 `mean ± std` 并注明 seeds 数。

## 5. 结果文件字段速查

| 任务 | 主指标（必报） | 附加必报 |
|---|---|---|
| 任务 1 | ACC、NMI、ARI | Silhouette；seed 均值±标准差 |
| 任务 2 | AUROC、AP | F1、Precision、Recall、Accuracy、混淆矩阵；分类别 + macro；阈值 |
| 任务 3 | RMSE、MAE、R² | 持续性基线、线性基线对比；n_test；划分 |
| 任务 4 | AUROC、AUPRC | F1、Precision、Recall、Accuracy、混淆矩阵；阈值与规则 |
| 拓展二 | support_percentage | incorrect / insufficient / per_company / api_failed / evaluation_complete |

## 6. 复现检查（合并前由 Review 人抽查）

1. 在干净工作区按任务 README 安装环境。
2. 确认 `data/raw/DM_2026_Dataset/...` 就位，运行一键命令。
3. 对比输出的 `metrics.json` 与已提交版本（固定 seed 下应一致；GPU 非确定性需注明容差）。
4. 抽查报告中 2–3 个数字与 `metrics.json` 对得上。