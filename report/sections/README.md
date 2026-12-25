# report/sections/ — 报告章节文件

每个任务一个独立的 `.tex` 章节文件，**只有一个 owner 写入**，避免主 `.tex` 并发冲突：

| 文件 | Owner | 内容 |
|---|---|---|
| `task1.tex` | 吴昌骏 | 任务 1 图像聚类章节 |
| `task2.tex` | 吴昌骏 | 任务 2 图像异常检测章节 |
| `task3.tex` | 林绍宁 | 任务 3 时间序列预测章节 |
| `task4.tex` | 林绍宁 | 任务 4 无监督疾病判断章节 |
| `extension.tex` | 林绍宁 | 拓展一：跨模态异常检测章节（已完成，已并入 `main`） |

约定：

- 从 `\section{...}` 开始，不写 `\documentclass` / 导言区；由整合人在 `report/course-report.tex` 中用 `\input{sections/taskN}` 引入。
- 小节按评分点组织：问题描述与定义 → 数据处理/特征表示 → 方法 → 实验结果与分析。
- 引用的图放 `report/figures/taskN/`，用相对路径 `figures/taskN/xxx.pdf`。
- 数字必须与 `tasks/<task>/results/<exp_id>/metrics.json` 一致，并在正文/表注注明 `exp_id`。
- 初稿建议 12/23 完成，12/25 定稿；通过任务分支 PR 合入。

当前状态（2026-12-24）：五个章节文件（`task1.tex`–`task4.tex`、`extension.tex`）均已合入 `main`；主文件 `course-report.tex` 已完成统稿并用 `\input` 合并五个章节，pdfLaTeX + BibTeX 三遍编译为 26 页（0 错误、0 Overfull、无未解析引用）。