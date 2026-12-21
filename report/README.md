# report/ — 课程报告工程

课程 LaTeX 报告模板（来自 `course-report-template.zip`）已复制到本目录并按本组两位成员完成作者区改造：

- 吴昌骏（学号 24371379，软件学院）
- 林绍宁（作者区当前为 `学号待补`、`院系待补` 占位，**12/25 前由林绍宁提供并补全**）
- `\shortauthors{吴昌骏、林绍宁}`

> 模板作者区已按本组两位成员配置；正文示例段落仍为课程模板占位内容，整合时替换。

## 编译

要求：TeX 环境包含 `ctex`、`CJK`、`zhmetrics`、`bm`、`algorithm`、`algpseudocode`、`tikz`、`pgfplots`、`placeins` 等宏包；编译器 **pdfLaTeX**。

```powershell
# 在 report/ 目录下（MiKTeX / TeX Live 且已装 Perl）
cd report
latexmk -pdf -outdir=build-course-report course-report.tex
```

```sh
# Git Bash / WSL / Linux / macOS
cd report
./build-course-report.sh
```

> **本机环境提示（2026-12-21 已验证）**：本机 MiKTeX 缺少 Perl，`latexmk` 会报 `perl` not found。可直接用 `pdflatex` + `bibtex`（在 `report/` 目录，PowerShell）：
>
> ```powershell
> $rd = (Get-Location).Path
> New-Item -ItemType Directory -Force build-course-report | Out-Null
> $env:TEXINPUTS="$rd\styles;$rd\fonts;"; $env:BIBINPUTS="$rd\bib;"; $env:BSTINPUTS="$rd\bib;"
> $env:TFMFONTS="$rd\fonts;"; $env:VFFONTS="$rd\fonts;"
> pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build-course-report course-report.tex
> bibtex build-course-report\course-report
> pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build-course-report course-report.tex
> pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build-course-report course-report.tex
> ```
>
> 已验证模板可编译通过（5 页占位内容 PDF）。也可直接用 Overleaf（pdfLaTeX，Main document 为 `course-report.tex`）。

- 构建产物：`report/build-course-report/`（缓存/辅助文件）与 `report/course-report.pdf`，均被 `.gitignore` 忽略，不提交。
- Overleaf：上传 `report/` 目录内容，Compiler 选 pdfLaTeX，Main document 选 `course-report.tex`。
- 模板详细排版规格见 [`模板使用说明.md`](模板使用说明.md)；写作与整合规范见 [`docs/report-guide.md`](../docs/report-guide.md)。

## 文件所有权

| 路径 | Owner（唯一写者） | 说明 |
|---|---|---|
| `report/course-report.tex` | 吴昌骏（整合人） | 主文件：合并章节、统稿、格式与编译 |
| `report/sections/task1.tex`、`task2.tex` | 吴昌骏 | 任务 1、2 章节初稿 |
| `report/sections/task3.tex`、`task4.tex`、`extension.tex` | 林绍宁 | 任务 3、4、拓展章节初稿 |
| `report/figures/taskN/` | 对应任务 owner | 最终报告图（矢量 PDF 优先） |
| `report/bib/course-report-references.bib` | 吴昌骏整合 | 其他人通过 Issue / PR 评论提供真实文献条目 |
| `report/styles/`、`report/fonts/`、`report/latexmkrc`、`report/build-course-report.sh` | 不修改 | 模板基础设施；字体约 42 MB 属已批准的入库例外 |

## 章节写作约定

- 每个任务一章，小节固定对应评分点：**问题描述与定义 → 图像特征表示 / 数据预处理与划分 / 数据处理与特征表示 → 方法 → 实验结果分析**。
- 章节文件从 `\section{...}` 开始（不含导言区），整合人用 `\input{sections/taskN}` 引入。
- 所有数字须可追溯到 `tasks/<task>/results/<exp_id>/metrics.json`；图必须由脚本生成并在 `report_assets/summary.md` 记录生成命令。
- 更多细则见 [`docs/report-guide.md`](../docs/report-guide.md)。

## 当前状态（2026-12-21）

- 模板已入库并改造为两位作者；**尚未写任何报告正文**。
- `sections/` 与 `figures/` 目前只有说明文件；章节初稿计划 12/23 起由各 owner 写入，12/25 起整合。