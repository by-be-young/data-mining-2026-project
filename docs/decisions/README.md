# 决策记录（ADR）

本目录记录影响多人协作或后续 AI Agent 工作的架构 / 协作 / 评测流程决策，避免"为什么这样定"只停留在聊天记录里。

## 规则

- 文件名：`NNNN-短横线标题.md`（四位编号递增）。
- 结构：状态（Proposed / Accepted / Superseded）、日期、决策人、背景、决策、备选方案与放弃原因、后果。
- 变更已有决策：不直接改原决策，新增 ADR 并在旧文件状态标注 `Superseded by NNNN`。
- 涉及分工/目录所有权/评测口径的变更必须同步更新 `docs/task-division.md`、`docs/experiment-protocol.md`、`AGENTS.md` 中受影响的部分。

## 索引

| 编号 | 标题 | 状态 | 日期 |
|---|---|---|---|
| [0001](0001-repo-layout-and-ownership.md) | 按数据模态划分工作流与仓库布局 | Accepted | 2026-12-21 |
| [0002](0002-optional-task-policy.md) | 拓展作业策略：暂缓决策、时间盒与 Go/No-Go | Superseded by 0003 | 2026-12-21 |
| [0003](0003-extension-choice.md) | 拓展作业选定拓展一（跨模态异常检测），暂缓至有余力再做（已执行完成，PR #5） | Accepted（已完成） | 2026-12-21 |