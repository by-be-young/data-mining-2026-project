# 任务上下文包索引

每个任务的上下文包都是该任务的"需求 + 数据事实 + 方法建议 + 评测口径 + 验收清单"，AI Agent 开工前必读。

| 任务 | 上下文包 | 工作目录 | Owner | 分支 | 当前状态 |
|---|---|---|---|---|---|
| 任务 1 图像无监督聚类（25 分） | [task1-cluster.md](task1-cluster.md) | `tasks/task1-cluster/` | 吴昌骏 | `task1-cluster`（已合并） | DONE（PR #1） |
| 任务 2 图像异常检测（25 分） | [task2-image-anomaly.md](task2-image-anomaly.md) | `tasks/task2-image-anomaly/` | 吴昌骏 | `task2-image-anomaly`（已合并） | DONE（PR #4） |
| 任务 3 时间序列预测（25 分） | [task3-weather-forecast.md](task3-weather-forecast.md) | `tasks/task3-weather-forecast/` | 林绍宁 | `task3-weather-forecast`（已合并） | DONE（PR #2） |
| 任务 4 无监督疾病判断（25 分） | [task4-thyroid.md](task4-thyroid.md) | `tasks/task4-thyroid/` | 林绍宁 | `task4-thyroid`（已合并） | DONE（PR #3） |
| 拓展一 跨模态异常检测（+10 分，分析短文） | [extension-cross-modal.md](extension-cross-modal.md) | `tasks/extension-cross-modal/` | 林绍宁 | `ext-cross-modal`（已合并删除） | DONE（PR #5） |

相关公共文档：

- 评分点与要求原文摘要：[../requirements.md](../requirements.md)
- 数据路径、统计与数据质量：[../data.md](../data.md)
- 评测指标、防泄漏规则、结果落盘：[../experiment-protocol.md](../experiment-protocol.md)
- 分工、目录所有权、分支与复核：[../task-division.md](../task-division.md)
- 当前进度：[../status.md](../status.md)