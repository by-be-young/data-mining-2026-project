# 拓展一：跨模态异常检测（已选定，暂不做，有余力再做）

| 项 | 内容 |
|---|---|
| 分值 | 最高加 10 分；总成绩按 100 分封顶（可用于抵消必做失分，但不是必须） |
| 当前状态 | **DEFERRED（暂不做，有余力再做）**；见 [ADR-0003](../decisions/0003-extension-choice.md) |
| Owner | 林绍宁（@Derawaze）；吴昌骏负责复核与报告合入 |
| 工作目录 | `tasks/extension-cross-modal/`（仅占位 README，本项目不写代码） |
| 分支（若启动） | `ext-cross-modal` |
| 成果文件 | `report/sections/extension.tex`（约 1–2 页分析短文）+ 真实参考文献（经吴昌骏合入 `report/bib/course-report-references.bib`） |

> **当前不要开展拓展工作**：优先完成 4 个必做任务的主结果与报告核心章节。
> 仅当 ADR-0003 启动条件全部满足且两人确认有余力时再启动；不满足则不选拓展，不影响必做 100 分。
> 本组**不选做拓展二（FinanceQA Agent）**。

## 1. 题目要求

回顾异常检测相关定义，分析任务 2（图像）与任务 4（表格）两种模态异常检测任务的异同；提出一种能同时检测两种模态异常的框架/方法（有监督/无监督设置均可），或论证为何无法统一。以分析报告为主，无代码要求。

## 2. 启动条件（ADR-0003，全部满足才动笔）

- [ ] 任务 1–4 主结果已冻结，`metrics.json` 齐全；
- [ ] 4 章报告初稿已合并到 `main`，报告可编译；
- [ ] 距离 12/27 18:00 提交仍有 ≥ 4 小时缓冲；
- [ ] 两人确认有余力，且不影响复现校验与打包演练。

满足后：由林绍宁从 `main` 新建 `ext-cross-modal` 分支，只写 `report/sections/extension.tex` 与文献条目，完成后开 PR 请吴昌骏复核合入；并更新任务 README 与 `docs/status.md` 工作日志。

## 3. 素材来源（启动后先读）

- 任务 2 上下文包 [`docs/tasks/task2-image-anomaly.md`](task2-image-anomaly.md)、最终 `tasks/task2-image-anomaly/report_assets/summary.md` 与已冻结的 `results/<exp_id>/metrics.json`；
- 任务 4 上下文包 [`docs/tasks/task4-thyroid.md`](task4-thyroid.md)、最终 `tasks/task4-thyroid/report_assets/summary.md` 与已冻结的 `results/<exp_id>/metrics.json`；
- `docs/experiment-protocol.md` 中任务 2、任务 4 的评测口径与防泄漏规则；
- 真实文献（Mahalanobis、One-Class SVM、Isolation Forest、Deep SVDD、PaDiM、PatchCore、CLIP 等，必须核实，不编造引用）。

## 4. 写作提纲建议

1. **问题重述与形式化对比**
   - 任务 2：图像级异常检测（hazelnut / zipper，训练含 good/bad，可做有监督或单类；测试 102 张）；
   - 任务 4：表格 6 维单类无监督（训练全正常，测试 1,933 行、阳性率 4.86%，存在协变量偏移与重复样本）；
   - 从数据类型、监督设定、异常定义、评价指标、样本量、数据质量/分布偏移等维度对比异同。
2. **统一框架提案**（任选其一或组合）
   - 统一“特征提取器 + 正常性打分器（距离 / 密度 / 重构 / 单类边界）+ 阈值校准”框架；
   - 图像用预训练或自监督特征，表格用特征编码器（MLP / 自监督），共享正常性打分与阈值选择协议；
   - 讨论少样本异常监督信号如何跨模态复用（若有监督 / 半监督设置）；
   - 讨论跨模态对齐（如 CLIP 风格）是否适用于工业图像 vs 医疗表格，并指出风险。
3. **差异导致不可完全统一的点**
   - 空间局部缺陷 vs 特征间联合分布异常；
   - 有监督 / 单类设定差异；可解释性要求；评价协议差异。
4. **结合任务 2、4 的实验证据**
   - 引用两任务已冻结的指标与失败案例，论证框架可行性与边界；不得修改或重算任务 2、4 的正式结果。
5. **参考文献**
   - 使用真实文献并在 `report/sections/extension.tex` 中引用；条目由吴昌骏合入 `report/bib/course-report-references.bib`。

## 5. 交付物与验收（仅启动后）

- [ ] `report/sections/extension.tex`（1–2 页，按第 4 节结构，含真实 `\cite`）
- [ ] 新增真实参考文献条目（PR 说明中列出，由吴昌骏合入 `report/bib/course-report-references.bib`）
- [ ] 不写代码；如做任何补充小实验（非必需），须在 `tasks/extension-cross-modal/` 记录配置与结果，不得改动任务 2、4 目录
- [ ] 更新 `docs/status.md` 工作日志
- [ ] 吴昌骏复核：数字与任务 2、4 已冻结 `metrics.json` 一致，无编造引用

## 6. AI Agent 起步提示

> 当前状态为 **DEFERRED（暂不做）**：除非用户明确要求启动且 ADR-0003 启动条件全部满足，否则**不要动笔、不要写代码、不要新建分支、不要修改任务 2/4**。
> 启动后：只写 `report/sections/extension.tex` 与真实文献条目，不做无关代码改动；引用数字前先核对对应任务的最终 `metrics.json`。