# tasks/ — 任务工作目录

每个任务一个独立目录，**只允许对应 Owner 写入**。目录内约定见 `docs/architecture.md` 第 3 节；每个任务的目标、数据、方法建议与验收标准见 `docs/tasks/` 对应上下文包。

| 任务 | 目录 | Owner | 分支 | 上下文包 | 状态 |
|---|---|---|---|---|---|
| 任务 1 图像聚类（25 分） | `tasks/task1-cluster/` | 吴昌骏 | `task1-cluster`（已合并） | `docs/tasks/task1-cluster.md` | DONE（PR #1） |
| 任务 2 图像异常检测（25 分） | `tasks/task2-image-anomaly/` | 吴昌骏 | `task2-image-anomaly`（已合并） | `docs/tasks/task2-image-anomaly.md` | DONE（PR #4） |
| 任务 3 时序预测（25 分） | `tasks/task3-weather-forecast/` | 林绍宁 | `task3-weather-forecast`（已合并） | `docs/tasks/task3-weather-forecast.md` | DONE（PR #2） |
| 任务 4 无监督疾病判断（25 分） | `tasks/task4-thyroid/` | 林绍宁 | `task4-thyroid`（已合并） | `docs/tasks/task4-thyroid.md` | DONE（PR #3） |
| 拓展一 跨模态异常检测（+10 分，分析短文） | `tasks/extension-cross-modal/` | 林绍宁 | `ext-cross-modal`（已合并删除） | `docs/tasks/extension-cross-modal.md` | DONE（PR #5） |

## 当前状态

**四个必做任务与拓展一均已完成并并入 `main`。** 每个任务目录含 `configs/`、`src/`、`results/`、`figures/`、`report_assets/`，环境与一键运行命令见各任务 `README.md`；`tasks/extension-cross-modal/` 为无代码分析短文，仅有 `README.md`。

## 规则速记

- 不跨任务 import；不共享虚拟环境；`shared/` 目前为空。
- 原始数据只读：`data/raw/DM_2026_Dataset/...`（`DM_DATA_ROOT` 环境变量，缺省路径）。
- 每个实验一个 `exp_id`，产出 `results/<exp_id>/{config.json, metrics.json, run.log}`。
- 测试标签/参考答案只用于最终评估，规则见 `docs/experiment-protocol.md`。
- 每次会话结束更新任务 README 实验日志 + `docs/status.md`。