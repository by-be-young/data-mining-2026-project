# AGENTS.md — AI Agent 工作手册

本文件是本仓库对一切 AI 编程助手 / Agent 的统一入口（`CLAUDE.md` 通过 `@AGENTS.md` 引入本文件）。
无论你代表哪位成员工作，先读完本文件与对应任务上下文包，再开始任何修改。

## 0. 项目速览

- 课程：数据挖掘导论 2026 大作业（北京航空航天大学）。
- 截止：**2026-12-27（周日）23:59**（校历第 16 周周日）。
- 当前阶段：**4 个必做任务与拓展一均已完成并并入 `main`，报告统稿与提交包整理进行中**（以 `docs/status.md` 为准）。
- 分值：4 个必做任务各 25 分（共 100）；拓展作业已选**拓展一（跨模态异常检测，无代码分析短文）**并已完成（ADR-0003，PR #5）；不选做拓展二 FinanceQA。
- 成员与所有权：

| 成员 | GitHub | 职责 | 负责目录 / 任务 |
|---|---|---|---|
| 吴昌骏 | `by-be-young` | 仓库与文档维护、报告整合 | `tasks/task1-cluster/`、`tasks/task2-image-anomaly/`；`report/course-report.tex`、`report/bib/`；仓库级文档 |
| 林绍宁 | `Derawaze` | 拓展一撰写 | `tasks/task3-weather-forecast/`、`tasks/task4-thyroid/`、`tasks/extension-cross-modal/`（分析短文，无代码）；对应报告章节 |

## 1. 开工前必读（按顺序）

1. 本文件（`AGENTS.md`）
2. `docs/status.md` —— 当前进度、下一步、阻塞
3. 你负责任务的上下文包 `docs/tasks/taskN-*.md`
4. `docs/experiment-protocol.md` —— 评测口径、防泄漏规则、结果落盘格式
5. `docs/data.md` —— 数据事实、标准路径、已知数据质量问题
6. `docs/task-division.md` —— 目录/分支/PR/交叉复核边界
7. `docs/architecture.md` —— 目录约定与接口契约
8. 若涉及报告：`docs/report-guide.md` 与 `report/README.md`

> 任务上下文包就是每个任务的"需求 + 数据 + 方法建议 + 验收标准"。读完再动手，不要按通用套路直接写代码。

## 2. 红线（不可违反）

1. **数据与凭证不入库**：`data/raw/`、`data/processed/`、`data/external/` 全部被 `.gitignore` 忽略；禁止 `git add -f` 数据、模型权重（`*.pt / *.pth / *.ckpt / *.safetensors / *.pkl` 等）或 `.env` / API Key。原始数据只读，不得修改。
2. **评测标签 / 参考答案隔离**：
   - 任务 1：`Cluster/cluster_labels.json` 仅在聚类完成后用于计算指标，**不得用于特征选择、调参或聚类过程**。
   - 任务 2：`image_anomaly_labels.json` 只含测试集 102 张的标签，**只在最终评估时使用**；模型/阈值/超参只能用训练集（含训练集内验证切分）确定。
   - 任务 3：按时间顺序划分训练/验证/测试；标准化、缺失处理等只能在训练段拟合；不得打乱时间顺序制造泄漏。
   - 任务 4：`test-set.csv` 的 `label` 列只用于最终评估；模型拟合、超参与阈值只能基于 `train-set.csv`（`label` 列不得出现在训练/选型流程中）。
   - 拓展一（已完成，无代码分析短文）：只写 `report/sections/extension.tex`；只能引用任务 2、4 已冻结的最终结果，不得改动其目录/结果或写入未记录数字；不选做 FinanceQA。
3. **禁止编造结果**：任何出现在 README、报告、图表、总结里的数字，必须能追溯到 `tasks/<task>/results/<exp_id>/metrics.json`。没有结果就写 `—` 或 `TODO`，不要填占位数字假装结果。
4. **目录隔离**：只写自己 owner 的目录与文件；**不要修改他人任务目录**。共享文件（根目录 `README.md`、`AGENTS.md`、`docs/` 公共文档、`report/course-report.tex`、`report/bib/`）由吴昌骏维护，其他人通过 Issue 或 PR 评论提议；`docs/status.md` 中任务 owner 只能更新自己的行并追加工作日志。
5. **一文件一写者**：同一时间一个文件/分支只有一个写作者；禁止两人在同一分支提交；不 force-push `main`；不重写已推送的公共历史。
6. **先固定拆分与阈值，再看测试集**：每个任务的最终实验配置一旦在测试集上评估过，如需改动必须换新 `exp_id` 并保留旧结果，不得覆盖。
7. **文档同步**：每次工作会话结束前更新任务 README 的实验日志表与 `docs/status.md`（自己的行 + 工作日志），否则视为工作未完成。

## 3. 工作流程（每次会话照做）

1. 同步与建分支：
   - `git pull --rebase origin main`
   - 四个任务分支（`task1-cluster` / `task2-image-anomaly` / `task3-weather-forecast` / `task4-thyroid`）与 `ext-cross-modal` 均已合并；后续改动从 `main` 新建短期分支（`docs/<主题>`、`taskN/<短描述>`）。分支规则见 `docs/task-division.md`。
2. 确认现状：读 `docs/status.md` 与任务 README 的"下一步"。
3. 小步提交：代码 + 配置 + `results/<exp_id>/metrics.json` + 更新任务 README 实验日志 + 报告片段（如有）。
4. 自检：逐条对照任务上下文包"交付物与验收清单"和 `docs/experiment-protocol.md`"结果记录清单"。
5. 更新 `docs/status.md`（只改自己的任务行 + 在文末追加一条工作日志）。
6. 开 PR：标题 `[taskN] <摘要>`；正文写清：做了什么、如何复现（命令）、关键指标与 `exp_id`、风险/待决问题；指定另一名成员 Review。
7. 至少 1 名非作者成员 Approve 后 Squash Merge 到 `main`，删除分支。紧急情况由另一名成员在 PR 中注明原因并确认后合并。

## 4. 环境与命令

四个必做任务均已落地代码，环境与运行命令见各任务 `README.md`（入口摘要见下表）。任务 `README.md` 顶部"环境与运行"写明：

- 环境创建与依赖安装命令（任务级 `requirements.txt`，Python 3.11+）
- 数据前置条件（`data/raw/DM_2026_Dataset/...`）
- 训练 / 推理 / 评估的一键可复现命令
- 期望耗时与硬件（CPU/GPU）

并在下表登记入口：

| 任务 | 目录 | 入口命令 | 维护人 |
|---|---|---|---|
| 任务 1 | `tasks/task1-cluster/` | `python tasks/task1-cluster/run_experiment.py --config tasks/task1-cluster/configs/e2_dinov2_vitb14_kmeans.yaml`（目录内另有 `python -m src.run_batch "*.yaml"` 全量入口） | 吴昌骏 |
| 任务 2 | `tasks/task2-image-anomaly/` | `python tasks/task2-image-anomaly/run_experiment.py --config tasks/task2-image-anomaly/configs/e2_dinov2_vits14_logreg.yaml`（目录内另有 `python -m src.run_batch "*.yaml"` 全量入口） | 吴昌骏 |
| 任务 3 | `tasks/task3-weather-forecast/` | `python tasks/task3-weather-forecast/src/run.py` | 林绍宁 |
| 任务 4 | `tasks/task4-thyroid/` | `python tasks/task4-thyroid/src/run.py` | 林绍宁 |
| 拓展一 | `tasks/extension-cross-modal/` | 不写代码（分析短文，已完成） | 林绍宁 |

## 5. 结果与报告的一致性

- 报告 / README 中的每个实验数字必须注明 `exp_id`，并能对应到 `tasks/<task>/results/<exp_id>/metrics.json`。
- 图表必须由代码生成并在 README 记录生成命令；不允许手工修改图中数据。
- 每个任务在 `tasks/<task>/report_assets/summary.md` 维护"最佳实验摘要"（exp_id、核心指标、表格、引用图路径），供报告整合人直接取用。

## 6. 任务上下文包索引

| 任务 | 上下文包 | 工作目录 | Owner | 分支 |
|---|---|---|---|---|
| 任务 1 图像聚类 | `docs/tasks/task1-cluster.md` | `tasks/task1-cluster/` | 吴昌骏 | `task1-cluster`（已合并） |
| 任务 2 图像异常检测 | `docs/tasks/task2-image-anomaly.md` | `tasks/task2-image-anomaly/` | 吴昌骏 | `task2-image-anomaly`（已合并） |
| 任务 3 时序预测 | `docs/tasks/task3-weather-forecast.md` | `tasks/task3-weather-forecast/` | 林绍宁 | `task3-weather-forecast`（已合并） |
| 任务 4 无监督疾病判断 | `docs/tasks/task4-thyroid.md` | `tasks/task4-thyroid/` | 林绍宁 | `task4-thyroid`（已合并） |
| 拓展一 跨模态异常检测（已完成） | `docs/tasks/extension-cross-modal.md` | `tasks/extension-cross-modal/` | 林绍宁 | `ext-cross-modal`（已合并删除） |

## 7. 提交前总检查（12/26 起逐项确认）

- [ ] 4 个必做任务均有可复现代码、任务 README（环境 + 运行命令）、最终结果与报告章节
- [ ] 所有指标来自最终锁定实验，报告 / README 数字与 `metrics.json` 一致
- [ ] 未使用测试标签调参（交叉复核人已确认）
- [ ] `git ls-files` 中无 `data/raw`、无大文件（单文件 < 20 MB）、无密钥
- [ ] `report/` 可干净编译出 `course-report.pdf`
- [ ] 分工说明 PDF 已由两人确认（姓名 + 百分比）
- [ ] 提交压缩包命名、内容与上传完成（见 `docs/submission.md`）

## 8. 文档维护

- 修改本文件需 PR 并经另一名成员同意；涉及分工/架构的变更同步写入 `docs/decisions/`。
- 本文件最后更新：2026-12-24（同步 4 个必做任务与拓展一完成状态、各任务入口命令）。