# 任务 4：无监督疾病判断（thyroid）

| 项 | 内容 |
|---|---|
| Owner | 林绍宁（@Derawaze） |
| 分支 | `task4-thyroid` |
| 上下文包 | [`docs/tasks/task4-thyroid.md`](../../docs/tasks/task4-thyroid.md) |
| 数据 | `data/raw/DM_2026_Dataset/thyroid/` |
| 状态 | TODO（见 [`docs/status.md`](../../docs/status.md)） |
| 当前最佳 exp_id | — |
| 核心指标（AUROC / AUPRC / F1） | — |

## 环境与运行（代码落地后立即补充）

- Python / 依赖安装：待补充（`requirements.txt` 落地后写入）
- 数据前置：`thyroid/train-set.csv`（1,839 行，无标签）、`thyroid/test-set.csv`（1,933 行；`label` 仅评估使用）
- 一键运行：待补充
- 评估命令：待补充
- 预期耗时 / 硬件：待补充

## 目录规划

```text
tasks/task4-thyroid/
├── README.md
├── requirements.txt
├── configs/              # 预处理、模型超参、阈值规则
├── src/                  # 拟合（仅 train）、打分、阈值、最终评估
├── results/<exp_id>/     # config.json, metrics.json, run.log, predictions.csv
├── figures/
└── report_assets/summary.md
```

## 实验日志

| exp_id | 日期 | 方法 | 预处理 | 阈值规则 | AUROC | AUPRC | F1 | 结论 |
|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — |

> 最小实验矩阵见上下文包第 6 节（E0–E5）；主结果必须用训练集确定的固定阈值；`test-set.csv` 的 `label` 只允许在最终评估脚本中读取。

## 下一步

- [ ] 确认/解压数据，核对 train 1,839 行 / test 1,933 行（1839 normal + 94 disease）
- [ ] E0 Mahalanobis（训练集统计）
- [ ] E1 One-Class SVM；E2 Isolation Forest / LOF；E3 GMM / KDE；E4 PCA/AE 重构；E5 集成与消融
- [ ] 统一阈值协议（如训练分数 97.5% 分位）并写入配置
- [ ] 图与章节：`report/figures/task4/`、`report/sections/task4.tex`、`report_assets/summary.md`
- [ ] 更新 `docs/status.md`，开 PR 请吴昌骏 Review

## 交付物清单

- [ ] 可复现代码 + 配置 + README（环境/运行命令）
- [ ] `results/<exp_id>/{config.json, metrics.json, run.log, predictions.csv}`
- [ ] 最终图（分数分布、ROC/PR 或指标对比、特征分布）与 `report_assets/summary.md`
- [ ] `report/sections/task4.tex` 初稿
- [ ] 交叉复核通过