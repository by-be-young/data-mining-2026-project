# 报告写作指南

> 报告工程位于 `report/`，主文件 `report/course-report.tex`（课程模板，已按两位作者修改）。
> 详细排版规格见 `report/模板使用说明.md`；整合人：吴昌骏。

## 1. 模板与编译

- 文档类：`acmart`（`sigconf,nonacm,screen`），双栏，US Letter，pdfLaTeX 编译，UTF-8。
- 字体随模板放在 `report/fonts/`，通过相对路径加载，无需安装字体。
- 本地编译（在 `report/` 目录）：

```powershell
# 方式 A：已安装 Perl 的 MiKTeX / TeX Live
cd report
latexmk -pdf -outdir=build-course-report course-report.tex

# 方式 B：Git Bash / WSL / Linux / macOS
./build-course-report.sh

# 方式 C：本机 MiKTeX 未装 Perl 时（2026-12-21 已验证可编译，5 页占位 PDF）
# 在 report/ 目录执行：设置 TEXINPUTS/BIBINPUTS/BSTINPUTS/TFMFONTS/VFFONTS 后
# 依次运行 pdflatex → bibtex build-course-report\course-report → pdflatex ×2
# 完整命令见 report/README.md「编译」小节

# 清理构建产物
latexmk -c -outdir=build-course-report
```

- Overleaf：将 `report/` 目录（或压缩包）上传为 New Project，Compiler 选 **pdfLaTeX**，Main document 选 `course-report.tex`。
- 构建产物 `report/build-course-report/` 与 `report/course-report.pdf` 已被 `.gitignore` 忽略，不提交；最终 PDF 由整合人单独交付/打包。
- 依赖宏包：`ctex`、`CJK`、`zhmetrics`、`bm`、`algorithm`、`algpseudocode`、`tikz`、`pgfplots`、`placeins` 等（TeX Live 完整环境或 MiKTeX 按需安装）。

## 2. 作者区（已配置）

`report/course-report.tex` 顶部已改为两位作者：

- 吴昌骏（学号 24371379，软件学院）
- 林绍宁（学号 24373146，软件学院）
- `\shortauthors{吴昌骏、林绍宁}`

不要恢复模板中的示例姓名。

## 3. 章节结构（与评分点一一对应）

模板已包含以下章节：引言、任务一、任务二、任务三、任务四、拓展任务、总结与展望、小组分工。各任务章节小节固定为：

| 小节 | 对应评分点 |
|---|---|
| 问题描述与定义 | x.0 问题的形式化描述（5 分） |
| 图像特征表示 / 数据预处理与划分 / 数据处理与特征表示 | x.1 特征处理 / 预处理+划分 / 方法选择理由（5 分） |
| 方法 | x.2 模型与设计思想（10 分） |
| 实验结果分析 | x.3 评估效果（5 分） |

写作要求：

- 每个任务必须回答：**如何形式化、如何处理数据/特征、为什么选这个方法、效果如何（含基线对比与误差/失败分析）**。
- 使用 `tasks/<task>/report_assets/summary.md` 作为素材来源；每个数字标注对应 `exp_id`（可在正文/表注写明"结果来自 exp_id: ..."）。
- 图用矢量 PDF 优先（`report/figures/taskN/`），表用三线表（模板 `booktabs`）；图题在下、表题在上。
- 引用真实文献（BibTeX，`report/bib/course-report-references.bib`），不编造引用。
- 中英文摘要与关键词在终稿阶段统一更新。

## 4. 文件所有权与整合流程

| 文件 / 目录 | Owner | 说明 |
|---|---|---|
| `report/course-report.tex` | 吴昌骏 | 只有整合人修改；负责 `\input{sections/taskN}` 合并与排版 |
| `report/sections/task1.tex`、`task2.tex` | 吴昌骏 | 任务 1、2 章节 |
| `report/sections/task3.tex`、`task4.tex` | 林绍宁 | 任务 3、4 章节 |
| `report/sections/extension.tex` | 林绍宁 | 拓展一：跨模态异常检测章节（已完成，已并入 `main`） |
| `report/figures/taskN/` | 对应任务 owner | 最终报告图（PDF/PNG） |
| `report/bib/course-report-references.bib` | 吴昌骏整合 | 其他人通过 PR 评论/Issue 提交条目 |
| `report/styles/`、`report/fonts/`、`report/latexmkrc` | 不要修改 | 模板基础设施 |

流程：

1. 各 owner 在**自己的任务分支**写 `report/sections/taskN.tex`（从 `\section{...}` 开始，不含导言区）并放入最终图。
2. PR 合入 `main`（另一方 Review 内容与数字）。
3. 12/25 起吴昌骏在 `report/course-report.tex` 中用 `\input{sections/taskN}` 替换模板示例正文，统一编译；排版问题由整合人修复，技术内容修改需回给 owner 确认。
4. 12/26 全量编译与终校。

## 5. 模板注意事项

- 模板正文里保留了大量示例段落（异质信息网络等），属于占位内容，整合时必须全部删除/替换；示例图、表、公式可作排版参考。
- 公式、符号：普通变量斜体，向量/张量按模板用 `\vect{}` / `\tensor{}`；行内/编号/无编号公式按模板示例。
- 跨栏图表用 `figure*` / `table*`；三线表用 `booktabs`；算法用 `algorithm` + `algpseudocode`。
- 页眉/页码/字体样式由 `styles/course-report.sty` 控制，不要改样式文件。
- 编译后检查：无 `??`（未解析引用）、无 `Overfull \hbox` 导致文字出界、中文字体正常、图表编号连续。

## 6. 终稿检查清单

- [ ] 摘要（中英文）写明四个必做任务的核心方法与量化结果，并补充拓展一的核心结论
- [ ] 每章包含形式化、数据处理、方法、实验结果（含表格/图）与分析
- [ ] 所有图与 `metrics.json` 一致、可重新生成
- [ ] 参考文献真实且格式统一
- [ ] 小组分工表与 `docs/task-division.md` 一致（姓名 + 百分比）
- [ ] 作者区信息完整（吴昌骏 24371379、林绍宁 24373146，软件学院）
- [ ] 无模板占位文字残留
- [ ] 最终 `course-report.pdf` 页数/排版符合模板要求