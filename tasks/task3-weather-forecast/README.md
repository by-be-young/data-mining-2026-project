# 任务 3：时间序列预测（CO₂ 下一时刻）

| 项 | 内容 |
|---|---|
| Owner | 林绍宁（@Derawaze） |
| 分支 | `task3-weather-forecast` |
| 上下文包 | [`docs/tasks/task3-weather-forecast.md`](../../docs/tasks/task3-weather-forecast.md) |
| 数据 | `data/raw/DM_2026_Dataset/weather.csv` |
| 状态 | TODO（见 [`docs/status.md`](../../docs/status.md)） |
| 当前最佳 exp_id | — |
| 核心指标（RMSE / MAE / R²） | — |

## 环境与运行（代码落地后立即补充）

- Python / 依赖安装：待补充（`requirements.txt` 落地后写入）
- 数据前置：`weather.csv`（26,200 行；哨兵值 `-9999` 与重复时间戳/100 分钟缺口处理规则写入配置）
- 一键运行：待补充
- 评估命令：待补充
- 预期耗时 / 硬件：待补充

## 目录规划

```text
tasks/task3-weather-forecast/
├── README.md
├── requirements.txt
├── configs/              # 划分切分点、清洗规则、窗口参数、模型超参
├── src/                  # 清洗、窗口切分、模型、评估、脚本入口
├── results/<exp_id>/     # config.json, metrics.json, run.log, predictions.csv
├── figures/
└── report_assets/summary.md
```

## 实验日志

| exp_id | 日期 | 清洗/划分 | 模型 | 验证 RMSE | 测试 RMSE | 测试 MAE | 测试 R² | 结论 |
|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — |

> 必须包含持续性基线与线性基线；最小实验矩阵见上下文包第 5 节（E0–E4）。所有窗口参数、切分点与缺失处理规则以 `results/<exp_id>/config.json` 为准。

## 下一步

- [ ] 确认/解压数据，核对 26,200 行与列名
- [ ] 处理 `-9999`、重复时间戳与 100 分钟缺口（规则写入配置）
- [ ] 按时间顺序划分训练/验证/测试；标准化仅在训练段拟合
- [ ] 构造 12×21 → 1 的滑动窗口；E0 持续性 + Ridge
- [ ] E1 树模型、E2 MLP、E3 LSTM/GRU/1D-CNN、E4 预处理对比/特征工程/集成
- [ ] 图与章节：`report/figures/task3/`、`report/sections/task3.tex`、`report_assets/summary.md`
- [ ] 更新 `docs/status.md`，开 PR 请吴昌骏 Review

## 交付物清单

- [ ] 可复现代码 + 配置 + README（环境/运行命令）
- [ ] `results/<exp_id>/{config.json, metrics.json, run.log, predictions.csv}`
- [ ] 最终图（预测曲线、误差分布、模型对比、残差分析）与 `report_assets/summary.md`
- [ ] `report/sections/task3.tex` 初稿
- [ ] 交叉复核通过