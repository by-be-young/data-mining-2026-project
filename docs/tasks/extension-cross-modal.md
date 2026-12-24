# 拓展一：跨模态异常检测（已完成）

| 项 | 内容 |
|---|---|
| 分值 | 最高加 10 分；总成绩按 100 分封顶（可用于抵消必做失分，但不是必须） |
| 当前状态 | **DONE（已完成并并入 `main`，PR #5，`228296f`，2026-12-22）**；见 [ADR-0003](../decisions/0003-extension-choice.md) |
| Owner | 林绍宁（@Derawaze）；吴昌骏复核并合入 |
| 工作目录 | `tasks/extension-cross-modal/`（仅 `README.md`，不写代码） |
| 分支 | `ext-cross-modal`（已合并删除） |
| 成果文件 | `report/sections/extension.tex`（分析短文，已并入 `main`） |
| 统稿待办 | 主文件 `report/course-report.tex` 的拓展占位段待替换为 `\input{sections/extension}`；Bates 脚注（arXiv:2104.08279）待加入 `report/bib/course-report-references.bib` 并改 `\cite{bates2021outliers}` |

> 本组选做拓展一：跨模态异常检测（无代码分析短文），已完成；本组**不选做拓展二（FinanceQA Agent）**。

## 1. 题目要求

回顾异常检测相关定义，分析任务 2（图像）与任务 4（表格）两种模态异常检测任务的异同；提出一种能同时检测两种模态异常的框架/方法（有监督/无监督设置均可），或论证为何无法统一。以分析报告为主，无代码要求。

## 2. 启动与完成记录

- [x] 任务 1–4 主结果已冻结，`metrics.json` 齐全
- [x] 4 章报告初稿已合并到 `main`，报告可编译
- [x] 距离 12/27 18:00 提交仍有 ≥ 4 小时缓冲
- [x] 两人确认有余力，且不影响复现校验与打包演练

执行过程：林绍宁从 `main` 新建 `ext-cross-modal` 分支，只写 `report/sections/extension.tex` 与文献条目；2026-12-22 开 PR #5，吴昌骏复核（数字与任务 2、4 冻结 `metrics.json` 一致，无编造引用；修正长 `exp_id` 断行与 `\paragraph` 标点），Approve 后 Squash merge 到 `main`（`228296f`），远程分支已删除。详见 `docs/status.md` 工作日志。

## 3. 素材来源

- 任务 2 上下文包 [`docs/tasks/task2-image-anomaly.md`](task2-image-anomaly.md)、最终 `tasks/task2-image-anomaly/report_assets/summary.md` 与已冻结的 `results/<exp_id>/metrics.json`（引用 `20261222-1634_e2_dinov2_vits14_logreg`）；
- 任务 4 上下文包 [`docs/tasks/task4-thyroid.md`](task4-thyroid.md)、最终 `tasks/task4-thyroid/report_assets/summary.md` 与已冻结的 `results/<exp_id>/metrics.json`（引用 `20261221-2123_thyroid`）；
- `docs/experiment-protocol.md` 中任务 2、任务 4 的评测口径与防泄漏规则；
- 真实文献（PatchCore/Roth 等、共形异常检测/Bates 等，已核实，不编造引用）。

## 4. 成文结构（已完成）

1. **问题分析**：从任务 2 拉链图像的漏检与任务 4 甲状腺记录的误报出发，对比两个任务可利用的监督信息与决策条件（表 `tab:ext-comparison`）。
2. **框架/方法设计**：分组正常参照库 + 最近邻打分 + 组内正常校准集共形 p 值；图像保留局部块特征，表格保留完整六维向量。
3. **结果与讨论**：统一方案尚未运行；给出验证方案、样本量与校准集分辨率的限制、两类失效情形；明确结果来源为任务 2、4 的冻结记录，不计作统一方案的实验结果。

## 5. 交付物与验收（已完成）

- [x] `report/sections/extension.tex`（分析短文，已并入 `main`）
- [ ] Bates 参考文献条目（arXiv:2104.08279）待统稿时加入 `report/bib/course-report-references.bib` 并替换脚注；PatchCore 引用 `roth2022` 已在 bib 中
- [x] 不写代码、未新增实验；未改动任务 2、4 目录
- [x] 更新 `docs/status.md` 工作日志
- [x] 吴昌骏复核：数字与任务 2、4 已冻结 `metrics.json` 一致，无编造引用

## 6. AI Agent 提示

> 本任务已完成并并入 `main`：`report/sections/extension.tex` 是最终稿，不要改动任务 2/4 的目录与结果，也不要新增实验。后续只允许统稿性修改（主文件替换占位段、补 Bates 文献条目并改 `\cite`）；修改前先核对任务 2、4 的冻结 `metrics.json`。