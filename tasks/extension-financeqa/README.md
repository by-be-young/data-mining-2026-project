# 拓展任务（二选一，最高 +10）

| 项 | 内容 |
|---|---|
| 状态 | **未启动 / PENDING_DECISION**（Go/No-Go：2026-12-24 19:00，见 [`ADR-0002`](../../docs/decisions/0002-optional-task-policy.md)） |
| Owner（若 Go） | 林绍宁（@Derawaze） |
| 分支（若 Go） | `ext-financeqa` |
| 上下文包 | [`docs/tasks/extension-financeqa.md`](../../docs/tasks/extension-financeqa.md) |
| 数据（拓展二） | `data/raw/DM_2026_Dataset/FinanceQA/` |

> **12/24 19:00 前禁止在此目录写代码。** 决策通过后，由 owner 更新本 README 与 `docs/status.md` 再开工。

## 若启动拓展二（FinanceQA Agent）

- 开工前必读原文：`FinanceQA/README.md`、`TASK.md`、`数据使用与作业完成流程.md`、`evaluation_only/评测说明.md`、`agent_workspace/data/schema.md`、`business_rules.md`、`filings/README.md`。
- 目录规划：

```text
tasks/extension-financeqa/
├── README.md                 # 系统架构、工具、环境、运行命令、成本
├── requirements.txt
├── src/                      # Agent、工具、检索索引构建、评估辅助
├── prompts/  skills/  memory/  # 初始版本留档（可复用 agent_workspace 原文件）
├── artifacts/                # 派生索引/语义视图（构建脚本可重建；大文件不入库）
├── outputs/<exp_id>/         # 预测 predictions.json + 工具日志 logs/
├── evaluation_outputs/<exp_id>/  # 独立评测结果（作答 Agent 不得检索）
└── report_assets/summary.md
```

- 硬性红线：
  - `evaluation_only/` 的 test 参考答案与评分反馈**不得用于设计方法或生成回答**；
  - 作答阶段不读取 `evaluation_only/` 与评分输出；
  - 固定代码/工具/prompt/Skill/初始 memory/准备产物后，一次自动跑完 test 19 题；先保存预测与日志，再独立评测；
  - 原始 `data/`、`train/`、`test/`、`contracts/` 只读不改；
  - 记录真实工具调用日志、配置、依赖版本、token 用量与耗时；首次正式结果不得覆盖。
- 评测指标：`support_percentage`、`incorrect_percentage`、`insufficient_percentage`、`per_company`、`average_support_percentage`、`api_failed`、`evaluation_complete`。

## 若改做拓展一（跨模态异常检测）

- 不写代码；由林绍宁在 `report/sections/extension.tex` 完成 1–2 页分析短文（任务 2 vs 任务 4 异同 + 统一框架/论证），参考文献经吴昌骏合入 `report/bib/`。

## 下一步

- [ ] 12/24 19:00 按 ADR-0002 判定 Go/No-Go 并记录
- [ ] Go：更新本 README（架构、命令、日志表）并开工
- [ ] No-Go：走拓展一，更新 `report/sections/extension.tex`
- [ ] 更新 `docs/status.md`