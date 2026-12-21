# 任务 2：图像异常检测

| 项 | 内容 |
|---|---|
| Owner | 吴昌骏（@by-be-young） |
| 分支 | `task2-image-anomaly` |
| 上下文包 | [`docs/tasks/task2-image-anomaly.md`](../../docs/tasks/task2-image-anomaly.md) |
| 数据 | `data/raw/DM_2026_Dataset/Image_Anomaly_Detection/` |
| 状态 | TODO（见 [`docs/status.md`](../../docs/status.md)） |
| 当前最佳 exp_id | — |
| 核心指标（AUROC / AP / F1） | — |

## 环境与运行（代码落地后立即补充）

- Python / 依赖安装：待补充（`requirements.txt` 落地后写入）
- 数据前置：`Image_Anomaly_Detection/{hazelnut,zipper}/{train/{good,bad},test}/` 与 `image_anomaly_labels.json`
- 一键运行：待补充
- 评估命令：待补充
- 预期耗时 / 硬件：待补充

## 目录规划

```text
tasks/task2-image-anomaly/
├── README.md
├── requirements.txt
├── configs/
├── src/                  # 数据读取、特征、模型、训练/验证、最终测试评估
├── results/<exp_id>/     # config.json, metrics.json, run.log, predictions.csv
├── figures/
└── report_assets/summary.md
```

## 实验日志

| exp_id | 日期 | 范式（单类/有监督） | 特征 / 模型 | AUROC | AP | F1 | 阈值 | 结论 |
|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — |

> 最小实验矩阵见上下文包第 5 节（E0–E4）；分类别 + macro 指标以 `metrics.json` 为准。**测试标签仅在最终评估脚本中使用。**

## 下一步

- [ ] 确认/解压数据，核对 train/test 计数（500 + 102）与测试标签 102 条
- [ ] 搭建目录与依赖（`requirements.txt`）
- [ ] E0/E1 单类基线（经典特征 + One-Class SVM/IForest；深度特征 + Mahalanobis/kNN）
- [ ] E2 有监督基线、E3 微调 CNN / patch 特征方法、E4 消融
- [ ] 验证集阈值选择规则落地并写入配置
- [ ] 图与章节：`report/figures/task2/`、`report/sections/task2.tex`、`report_assets/summary.md`
- [ ] 更新 `docs/status.md`，开 PR 请林绍宁 Review

## 交付物清单

- [ ] 可复现代码 + 配置 + README（环境/运行命令）
- [ ] `results/<exp_id>/{config.json, metrics.json, run.log, predictions.csv}`
- [ ] 最终图（分数分布、混淆矩阵、错分样例）与 `report_assets/summary.md`
- [ ] `report/sections/task2.tex` 初稿
- [ ] 交叉复核通过