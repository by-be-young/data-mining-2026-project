# 拓展一　跨模态异常检测

林绍宁撰写，吴昌骏复核。分支 `ext-cross-modal`，状态 **DONE**（PR #5 已 Squash merge 到 `main`，`228296f`，2026-12-22；远程分支已删除）。

[报告章节](../../report/sections/extension.tex) 从拉链图像的漏检和甲状腺记录的误报出发，讨论如何让不同模态共用一套报警规则。我们为榛子、拉链和甲状腺记录分别建立正常参照库，按最近邻距离打分，再用各组独立的正常校准集计算尾部排名。图像保留局部特征，表格保留完整的六维组合。

这是分析短文，未训练新模型，也没有新增测试结果。

## 复核依据

| 来源 | 对应内容 |
|---|---|
| [任务二冻结记录](../task2-image-anomaly/results/20261222-1634_e2_dinov2_vits14_logreg/metrics.json) | `data.test_counts` 与 `per_category.zipper`。拉链案例用种子 0 的分类阈值和混淆矩阵，区别于三个种子的宏平均。 |
| [任务四冻结记录](../task4-thyroid/results/20261221-2123_thyroid/metrics.json) | `metrics.models.RobustKDE`、`metrics.audit` 和 `metrics.split`。报警数为真阳性与假阳性之和。 |
| [任务二原划分](../task2-image-anomaly/report_assets/summary.md) | 每类 40 张正常验证图。统一方案假设单独留作校准，不复用这些图选参。 |

校准集有 n 个样本时，最小 p 值为 1/(n+1)。文中 1% 是说明样本量限制的假设报警水平。99 张是达到该分辨率的最低要求，不能据此推断实际召回率。

## 报告整合

统稿时用 `\input{sections/extension}` 替换主文件 `report/course-report.tex` 中拓展任务的整段占位内容（当前 `main` 上主文件仍为占位稿）。章节已包含节标题和 `sec:extension` 标签。

局部特征库引用已有的 [Roth 等，CVPR 2022](https://arxiv.org/abs/2106.08265)（`roth2022`，已在 bib 中）。校准方法引用 [Bates 等，Testing for Outliers with Conformal p-values](https://arxiv.org/abs/2104.08279)，目前以脚注给出；统稿时把 PR 附带的 BibTeX 条目加入 `report/bib/course-report-references.bib`（`bates2021outliers`）并用 `\cite` 替换脚注。

## 排版复核

2026-12-22 在主报告副本中替换拓展占位段，用 pdfLaTeX、BibTeX、pdfLaTeX 两遍完成编译。核对第 5 页，两个实验编号均在栏内，三处段落标题由 acmart 自动补句点。占位稿的附录分工表仍跨页，统稿后需重新检查。
