# 拓展任务上下文包（二选一，最高 +10）

| 项 | 内容 |
|---|---|
| 分值 | 最高加 10 分；总成绩按 100 分封顶（可用于抵消必做失分） |
| 当前状态 | **未启动 / 待决策**（Go/No-Go：2026-12-24 19:00，见 [ADR-0002](../decisions/0002-optional-task-policy.md)） |
| 若 Go 的 Owner | 林绍宁（@Derawaze）牵头；吴昌骏负责评测复核、报告合入 |
| 工作目录 | `tasks/extension-financeqa/`（拓展二）；拓展一不写代码，章节直接进 `report/sections/extension.tex` |
| 默认分支 | `ext-financeqa`（若启动） |

> **重要**：12/24 19:00 前不启动拓展，全员优先保证 4 个必做任务的结果与报告初稿。
> 任何情况下不得为了拓展牺牲必做任务的复现与报告质量。

## 1. 两个选项对比

| 选项 | 形态 | 预估成本 | 主要风险 | 适合条件 |
|---|---|---|---|---|
| 拓展一：跨模态异常检测 | 分析短文（约 1–2 页，无代码） | 低（可复用任务 2、4 的实验与文献） | 深度不足得分低；需要清晰论点与文献支撑 | 时间紧张、无法投入 API/工程时 |
| 拓展二：企业财务问答 Agent | 完整 Agent 系统 + 实验分析 | 高（数据索引、Agent 工具链、评测、API 费用） | 挤占必做时间；test 规则严格；评测需 LLM API | 必做已稳定、有 LLM API 可用、至少 2 天余量 |

## 2. 决策规则（阶段结论）

- **12/24 19:00 前**：不启动，专注必做。
- **12/24 19:00 Go/No-Go**（全部满足才 Go 拓展二）：
  1. 4 个必做任务均已有最终候选结果 + `metrics.json`；
  2. 4 章报告初稿完成；
  3. 有成员能牵头（默认林绍宁），且有可用的 LLM API 与预算；
  4. 距提交仍 ≥ 2 天。
- **Go**：林绍宁牵头拓展二，吴昌骏负责评测复核与文档；分支 `ext-financeqa`；严格按 `FinanceQA/TASK.md` 执行。
- **No-Go**：默认选**拓展一**，由林绍宁在 12/25 完成短文初稿（不写代码），吴昌骏合入报告。
- 决策结果必须更新本文件顶部状态与 ADR-0002。

---

## 3. 拓展二：企业财务问答 Agent 系统（若 Go）

### 3.1 任务目标与系统要求

设计并实现一个可复用的大模型 Agent：输入公司 CIK 与英文问题，自主选择查询 SQLite 财务数据库、检索本地年报、计算指标或核查结果，形成有依据的回答。

- **同一套系统**自动处理不同公司/问题，无需逐题人工改程序、SQL 或答案。
- 大模型应参与行动决策（根据证据与工具返回决定下一步或结束）；运行日志要展示真实工具调用、参数、结果及错误处理。
- 不要求多 Agent、不要求每题很多轮；但"预先固定每题全部步骤、仅让模型润色流水线结果"不符合要求。
- 可使用 LangChain / LangGraph、Deep Agents、DSH、OpenAI Agents SDK、Claude Agent SDK、Google ADK 等，或直接调模型 API 实现决策与工具循环。

### 3.2 数据与本地路径

详见 `docs/data.md` 第 7 节。原始位置：`data/raw/DM_2026_Dataset/FinanceQA/`。

- 6 家公司 56 题：train 4 家 37 题（Snowflake 9、Moderna 10、ServiceNow 8、Norfolk Southern 10）；test 2 家 19 题（Palantir 10、Abbott 9）。
- `agent_workspace/data/finance.db`（SQLite，36,384,768 字节）、`schema.md`、`business_rules.md`、`companies.json`、9 份年报 HTML（`filings/<CIK>/*.htm`，目录见 `filings/README.md`）。
- `agent_workspace/train/`（37 题 + 参考答案）、`agent_workspace/test/questions.json`（19 题，无答案）。
- `agent_workspace/prompts/agent_system.txt`、`agent_workspace/contracts/`（固定协议，不修改）。
- `evaluation_only/`（评测脚本、检查器 prompt、test 参考答案）——**作答 Agent 不得读取**。

### 3.3 必须遵守的使用边界（原文要求）

| 阶段 | 规则 |
|---|---|
| train | 问题、参考答案与评测反馈可用于开发优化；不要求训练模型参数 |
| test | 先固定代码、工具、prompt、Skill、初始 memory 与准备产物 → 一次自动完成 19 题 → 保存整批预测与工具日志 → 再独立评测 |
| 禁止 | 用 test 参考答案或评分反馈设计/修改方法；按 test 题号手工准备答案、SQL 或改程序 |
| 运行状态 | 每题从同一初始 memory 与准备产物开始，题间状态不带入下一题 |
| 原文件 | `data/`、`train/`、`test/`、`contracts/` 只读不改；派生材料另存（如 `artifacts/`、`outputs/`） |
| 日志 | 记录真实工具调用、参数、结果/结果文件、错误与耗时；不要求隐藏思维链 |

### 3.4 推荐工作流程（先基础后优化）

1. **读原文**：`FinanceQA/README.md`、`TASK.md`、`数据使用与作业完成流程.md`、`agent_workspace/data/schema.md`、`business_rules.md`、`filings/README.md`、`evaluation_only/评测说明.md`。
2. **基础 Agent**：数据检查 → 构造最小可用工具（SQL 查询、指标计算、年报检索）→ 模型决策循环 → 在 train 37 题上跑通 → 保存预测与工具日志 → 用 `evaluate.py --split train` 评测。
3. **优化方向（选 1–2 个做深并做消融）**：
   - 数据结构：指标映射/语义视图/查询模板/检索索引；年报按公司、章节、报告期切分并保留表格与来源位置；
   - Skill / 流程：参数化指标定位、期间检查、跨期计算、口径核对；
   - memory：保存 train 阶段验证过的规则、查询模式、失败经验（初始 memory 固定并留档）；
   - Agent 行为：工具选择、错误处理、结果自检、结束条件、预算控制。
4. **固定方案 → test**：冻结代码/配置/prompt/Skill/初始 memory/准备产物；自动跑完 19 题并保存预测、日志、配置；**之后**才运行独立评测。
5. **实验分析**：基础方法 vs 改进方法（保持模型、题目、工具预算、停止条件、检查器配置一致；分别记录预处理成本与逐题成本：token 用量、耗时）。

### 3.5 评测命令（来自 `evaluation_only/评测说明.md`，在 `agent_workspace/` 下执行）

```bash
# 1) 仅检查预测格式（不调模型、不读参考答案）
python3 ../evaluation_only/evaluate.py --split test --predictions outputs/test_v1/predictions.json --check-only --output ../evaluation_outputs/test_v1/check.json

# 2) 导出评测请求（不调模型，便于检查 prompt）
python3 ../evaluation_only/evaluate.py --split test --predictions outputs/test_v1/predictions.json --export-requests ../evaluation_outputs/test_v1/judge_requests.json --output ../evaluation_outputs/test_v1/request_report.json

# 3) 调用检查器模型评测（需配置 LLM_API_KEY；检查器模型与 prompt 在各方案间保持一致）
export LLM_API_KEY='...'
python3 ../evaluation_only/evaluate.py --split test --predictions outputs/test_v1/predictions.json --judge-url https://<服务地址>/v1/chat/completions --model <评测模型> --output ../evaluation_outputs/test_v1/score.json
```

- 预测文件为 JSON 数组，每条至少含 `question_id` 与 `answer`（字符串），格式见 `contracts/prediction.schema.json`。
- 评测指标：`support_percentage`、`incorrect_percentage`、`insufficient_percentage`、`per_company`、`average_support_percentage`、`api_failed`、`evaluation_complete`。
- 评分输出放 `evaluation_outputs/<exp>/`，不供作答 Agent 检索；首次正式 test 结果不得覆盖。

### 3.6 交付物与验收清单（若 Go）

- [ ] `tasks/extension-financeqa/README.md`：系统架构、工具清单、环境与依赖、一键运行命令、成本/耗时
- [ ] 代码 + 配置 + 初始 prompt / Skill / memory 版本留档
- [ ] 数据准备方法与派生索引构建说明（可重建）
- [ ] train 预测、日志与评测结果（基础 vs 改进，多组实验独立目录）
- [ ] test 正式预测（19 题）、真实工具日志、运行配置与依赖版本、模型用量与耗时
- [ ] test 独立评测结果（`evaluation_outputs/` 对应文件）与实验分析
- [ ] `report/sections/extension.tex` + `report/figures/extension/`（如有）
- [ ] 更新 `docs/status.md`
- [ ] 吴昌骏复核：test 隔离流程合规、结果可追溯

### 3.7 常见坑

- 看了 test 参考答案/评分反馈后回头改方法 → 违反诚信约定，正式结果失效。
- 作答 Agent 运行时检索到 `evaluation_only/` 或 `evaluation_outputs/` → 必须隔离路径/权限并在日志中可验证。
- 每题修改 prompt/SQL 模板/初始 memory → 不允许；必须同一套系统自动处理。
- 只有最终答案没有工具日志 → 不符合提交要求。
- 对比实验未固定检查器配置/预算，导致不可比。
- API Key 写入代码或日志 → 严禁。

---

## 4. 拓展一：跨模态异常检测（No-Go 时的默认选项，无代码）

### 4.1 题目要求

回顾异常检测相关定义，分析任务 2（图像）与任务 4（表格）两种模态异常检测任务的异同；提出一种能同时检测两种模态异常的框架/方法（有监督/无监督设置均可），或论证为何无法统一。

### 4.2 写作提纲建议

1. **问题重述与形式化对比**：任务 2（图像级、2 类、训练含 50 异常/类、有监督可得）vs 任务 4（表格 6 维、训练全正常、单类无监督、4.86% 阳性）；从数据类型、监督设定、异常定义（语义/样本级）、评价指标、样本量、协变量偏移等维度对比异同。
2. **统一框架提案**（任选其一或组合）：
   - 统一"特征提取器 + 正常性打分器（距离/密度/重构/单类边界）+ 阈值"框架；
   - 图像用预训练/自监督特征，表格用特征编码器（MLP/自监督），共享正常性打分与阈值校准协议；
   - 讨论少样本异常监督信号如何跨模态复用（若有监督/半监督设置）；
   - 讨论跨模态对齐（如 CLIP 风格）是否适用于工业图像 vs 医疗表格，并指出风险。
3. **差异导致不可完全统一的点**：空间局部缺陷 vs 特征间联合分布异常；有监督 vs 单类设定；可解释性要求；评价协议差异。
4. **结合任务 2、4 的实验证据**：引用两任务的指标与失败案例，论证框架的可行性与边界。
5. **参考文献**：Mahalanobis、One-Class SVM、Isolation Forest、Deep SVDD、PaDiM、PatchCore、CLIP 等（使用真实文献，BibTeX 引用，不编造）。

### 4.3 交付物

- [ ] `report/sections/extension.tex`（1–2 页，按 4.2 结构）
- [ ] `report/bib/course-report-references.bib` 新增真实参考文献（通过吴昌骏合入）
- [ ] 不需代码；如做任何小实验须在任务目录记录（可选）
- [ ] 更新 `docs/status.md`

## 5. AI Agent 起步提示

> 当前状态为"待决策"。**不要提前写拓展代码**。若用户明确要求启动拓展二：先确认 Go/No-Go 已通过，再读 `FinanceQA/TASK.md` 原文与 `docs/experiment-protocol.md` 拓展二规则，在 `tasks/extension-financeqa/` 内工作；任何情况下不得读取 `evaluation_only/` 中的 test 参考答案来设计方案。若启动拓展一：只写 `report/sections/extension.tex` 与参考文献，不做无关代码改动。