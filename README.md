# 数据挖掘导论 2026 课程大作业

> 四个必做任务：图像聚类 · 图像异常检测 · 时间序列预测 · 无监督疾病判断。
> 拓展作业：**拓展一（跨模态异常检测，无代码分析短文）已完成**并并入 `main`（PR #5，见 [ADR-0003](docs/decisions/0003-extension-choice.md)）。
> **当前阶段：4 个必做任务与拓展一均已完成并并入 `main`；章节初稿齐备，报告统稿与提交包整理进行中（2026-12-24，以 [docs/status.md](docs/status.md) 为准）。**

## 团队与分工

| 成员 | GitHub | 职责 | 负责内容 | 分工占比（拟） |
|---|---|---|---|---|
| 吴昌骏 | [@by-be-young](https://github.com/by-be-young) | 仓库与文档维护 / 报告整合 | 任务 1 图像聚类、任务 2 图像异常检测；仓库与文档治理；报告统稿、编译与提交 | 50% |
| 林绍宁 | [@Derawaze](https://github.com/Derawaze) | 拓展一撰写 | 任务 3 时间序列预测、任务 4 无监督疾病判断；拓展一（跨模态异常检测，分析短文，已完成）；交叉复核任务 1、2 | 50% |

- 按**数据模态**拆分（图像 vs 表格/时序），每人独占两个任务的目录、分支、实验与报告章节，互不阻塞。
- 交叉复核：林绍宁 Review 任务 1/2；吴昌骏 Review 任务 3/4（及拓展一）。
- 完整规则见 [docs/task-division.md](docs/task-division.md)。分工百分比在提交前按实际贡献最终确认。

## 关键时间

- **截止**：2026-12-27（周日）23:59（校历第 16 周周日）
- **提交物**：实现报告 PDF、代码仓库链接（README 写明环境配置与运行方法）、小组分工明细表 PDF
- **提交位置与命名**：见 [docs/submission.md](docs/submission.md)
- **逐日计划与关键检查点**：见 [docs/roadmap.md](docs/roadmap.md)

## 任务一览

| 任务 | 内容 | 数据 | 分值 | Owner | 上下文包 | 状态 |
|---|---|---|---|---|---|---|
| 任务 1 | 图像无监督聚类（6 类 × 100 张） | `Cluster.zip` | 25 | 吴昌骏 | [task1-cluster](docs/tasks/task1-cluster.md) | DONE（已并入 `main`，PR #1） |
| 任务 2 | 图像异常检测（hazelnut / zipper） | `Image_Anomaly_Detection.zip` | 25 | 吴昌骏 | [task2-image-anomaly](docs/tasks/task2-image-anomaly.md) | DONE（已并入 `main`，PR #4） |
| 任务 3 | 时间序列预测（预测下一时刻 CO₂） | `weather.csv` | 25 | 林绍宁 | [task3-weather-forecast](docs/tasks/task3-weather-forecast.md) | DONE（已并入 `main`，PR #2） |
| 任务 4 | 无监督疾病判断（thyroid） | `thyroid.zip` | 25 | 林绍宁 | [task4-thyroid](docs/tasks/task4-thyroid.md) | DONE（已并入 `main`，PR #3） |
| 拓展一 | 跨模态异常检测（无代码分析短文） | 任务 2/4 结果 | +10（封顶 100） | 林绍宁 | [extension-cross-modal](docs/tasks/extension-cross-modal.md) | DONE（已并入 `main`，PR #5） |

> 必做任务合计 100 分；拓展作业最高加 10 分，总成绩按 100 分封顶。

## 仓库结构

```text
.
├── README.md                  # 本文件：项目总览
├── AGENTS.md                  # AI Agent 工作手册（统一入口与红线）
├── CLAUDE.md                  # 指向 AGENTS.md
├── docs/                      # 项目文档（需求、数据、架构、分工、协议、路线图、状态）
│   ├── tasks/                 # 每个任务的上下文包（AI Agent 开工前必读）
│   └── decisions/             # 架构 / 协作决策记录（ADR）
├── tasks/                     # 四个必做任务 + 拓展一（分析短文）：代码、配置、结果、图表与报告素材
├── shared/                    # 预留公共工具目录（当前为空）
├── report/                    # 报告工程：主文件（统稿中）、章节初稿（sections/）、报告图（figures/）、文献（bib/）
│   ├── sections/              # 按任务拆分的章节文件（owner 各自维护）
│   └── figures/               # 报告用图（按任务分目录）
└── data/                      # 数据占位目录（raw/ 等均被 .gitignore 忽略，不入库）
```

## 数据

原始数据约 1.15 GB，**不入库**。下载链接、解压后的标准路径、样本量、字段、缺失/哨兵值、校验和等全部记录在 [docs/data.md](docs/data.md)。

约定：所有代码通过环境变量 `DM_DATA_ROOT` 读取数据根目录，缺省为 `data/raw/DM_2026_Dataset`；禁止硬编码绝对路径。

## 文档索引

| 文档 | 用途 |
|---|---|
| [AGENTS.md](AGENTS.md) | AI Agent / 协作者工作手册：必读顺序、红线、工作流 |
| [docs/requirements.md](docs/requirements.md) | 作业要求与评分点总览（不含原始 PDF） |
| [docs/data.md](docs/data.md) | 数据集事实清单、本地路径、质量备注、校验和 |
| [docs/architecture.md](docs/architecture.md) | 目录约定、模块边界、结果落盘格式、环境约定 |
| [docs/task-division.md](docs/task-division.md) | 分工、目录所有权、分支/PR、交叉复核、报告分工 |
| [docs/experiment-protocol.md](docs/experiment-protocol.md) | 各任务评测指标、防泄漏规则、结果记录规范 |
| [docs/roadmap.md](docs/roadmap.md) | 逐日里程碑、交叉复核节点、关键检查点 |
| [docs/status.md](docs/status.md) | **当前进度看板**（每次工作会话后更新） |
| [docs/submission.md](docs/submission.md) | 提交清单、压缩包命名与最终检查 |
| [docs/report-guide.md](docs/report-guide.md) | 报告模板使用、章节结构与写作规范 |
| [docs/tasks/](docs/tasks/README.md) | 任务 1–4 与拓展一的上下文包 |
| [docs/decisions/](docs/decisions/README.md) | ADR：为什么这样分工与布局、拓展选题 |
| [report/README.md](report/README.md) | 报告工程说明（模板已改造为两位作者） |

## 给 AI Agent 的入口

1. 先读 [AGENTS.md](AGENTS.md)，再读 [docs/status.md](docs/status.md) 和对应任务的上下文包。
2. 只修改自己 owner 的目录/文件，按 [docs/task-division.md](docs/task-division.md) 的分支与 PR 规则提交。
3. 四个必做任务与拓展一均已完成：**不得虚构结果或数字**；所有指标必须能追溯到 `tasks/<task>/results/<exp_id>/metrics.json`，进度以 `docs/status.md` 为准。

## 课程资源说明

- 课程下发的原始 PDF 与数据压缩包不收入仓库；要求已整理进 [docs/requirements.md](docs/requirements.md)，数据事实整理进 [docs/data.md](docs/data.md)。
- 报告模板来自课程 `course-report-template.zip`，已按本组成员信息改造并放在 `report/`（见 [report/README.md](report/README.md)）。