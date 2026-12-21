# 任务 1：图像无监督聚类

| 项 | 内容 |
|---|---|
| Owner | 吴昌骏（@by-be-young） |
| 分支 | `task1-cluster` |
| 上下文包 | [`docs/tasks/task1-cluster.md`](../../docs/tasks/task1-cluster.md) |
| 数据 | `data/raw/DM_2026_Dataset/Cluster/` |
| 状态 | TODO（见 [`docs/status.md`](../../docs/status.md)） |
| 当前最佳 exp_id | — |
| 核心指标（ACC / NMI / ARI） | — |

## 环境与运行（代码落地后立即补充）

- Python / 依赖安装：待补充（`requirements.txt` 落地后写入）
- 数据前置：`DM_DATA_ROOT`（缺省 `data/raw/DM_2026_Dataset`）下的 `Cluster/dataset/`（600 张 PNG）与 `Cluster/cluster_labels.json`
- 一键运行：待补充
- 评估命令：待补充
- 预期耗时 / 硬件：待补充

## 目录规划

```text
tasks/task1-cluster/
├── README.md
├── requirements.txt
├── configs/              # 每个 exp 一份配置
├── src/                  # 数据处理、特征、聚类、评估、脚本入口
├── results/<exp_id>/     # config.json, metrics.json, run.log, predictions（可选）
├── figures/              # 探索性图
└── report_assets/summary.md
```

## 实验日志

| exp_id | 日期 | 特征 | 聚类算法 | ACC | NMI | ARI | Silhouette | 结论 |
|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — |

> 最小实验矩阵见上下文包第 5 节（E0–E4）；每个 exp 的完整指标以 `results/<exp_id>/metrics.json` 为准。

## 下一步

- [ ] 确认/解压数据并核对 600 张图像与类别计数
- [ ] 搭建目录与依赖（`requirements.txt`）
- [ ] E0 基线（像素/PCA + KMeans）→ 写出首个 `metrics.json`
- [ ] E1 经典特征、E2 预训练深度特征、E3 聚类算法对比、E4 消融
- [ ] 图与章节：`report/figures/task1/`、`report/sections/task1.tex`、`report_assets/summary.md`
- [ ] 更新 `docs/status.md`，开 PR 请林绍宁 Review

## 交付物清单

- [ ] 可复现代码 + 配置 + README（环境/运行命令）
- [ ] `results/<exp_id>/{config.json, metrics.json, run.log}`
- [ ] 最终图（混淆矩阵、指标对比、t-SNE/UMAP）与 `report_assets/summary.md`
- [ ] `report/sections/task1.tex` 初稿
- [ ] 交叉复核通过