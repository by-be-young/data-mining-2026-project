# report/figures/ — 报告最终图

按任务分目录，由对应任务 owner 写入最终选入报告的图（矢量 PDF 优先；PNG 分辨率 ≥ 300 dpi）：

```text
report/figures/
├── task1/    # 吴昌骏：聚类指标对比、混淆矩阵、t-SNE/UMAP
├── task2/    # 吴昌骏：分数分布、混淆矩阵、错分样例、类别对比
├── task3/    # 林绍宁：预测曲线、误差分布、模型对比、残差分析
├── task4/    # 林绍宁：分数分布、ROC/PR、指标对比
└── extension/  # 林绍宁（拓展一，有余力再做；分析短文通常无图）
```

约定：

- 图片由 `tasks/<task>/` 中的脚本生成，**不要手工改图**；生成命令记录在 `tasks/<task>/report_assets/summary.md`。
- 文件名语义化：`task1_metrics_comparison.pdf`、`task3_pred_curve_test.pdf` 等。
- 探索性/中间图留在各自 `tasks/<task>/figures/`，不要放这里。
- 当前为空（占位说明文件除外）。