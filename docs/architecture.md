# 仓库架构与工程约定

> 状态：设计定稿（2026-12-21）；4 个必做任务与拓展一均已落地并并入 `main`（2026-12-24 同步）。所有代码、实验与报告产物按本文件约定落位。
> 维护人：吴昌骏；变更需 PR 并经另一名成员同意（重大变更记入 `docs/decisions/`）。

## 1. 设计原则

1. **任务隔离**：每个任务自成一体（代码、配置、结果、图、报告素材都在自己的目录），任务之间不 import、不共享运行环境，降低并行开发的相互干扰。
2. **数据与代码分离**：原始数据与派生数据均不入库；代码只读原始数据，派生数据写入 `data/processed/`（可重建）。
3. **实验可追溯**：每个实验一个 `exp_id`，结果、配置、日志落盘；报告与 README 的数字必须能指回 `metrics.json`。
4. **文档即上下文**：`docs/tasks/*.md` 是每个任务的上下文包；任务 README 是运行入口；`docs/status.md` 是进度看板。
5. **评测与建模分离**：测试标签/参考答案仅用于最终评估；评测脚本单独存放或独立入口，不参与训练/选型。

## 2. 目标仓库结构

```text
.
├── README.md                     # 项目总览（吴昌骏维护）
├── AGENTS.md / CLAUDE.md         # AI Agent 工作手册（吴昌骏维护）
├── .gitignore
├── docs/                         # 公共文档（吴昌骏维护；task owner 可更新 status.md 自己的行）
│   ├── requirements.md
│   ├── data.md
│   ├── architecture.md
│   ├── task-division.md
│   ├── experiment-protocol.md
│   ├── roadmap.md
│   ├── status.md
│   ├── submission.md
│   ├── report-guide.md
│   ├── tasks/                    # 任务上下文包（每个任务一份）
│   └── decisions/                # ADR（架构/协作决策记录）
├── tasks/
│   ├── README.md                 # 任务目录索引
│   ├── task1-cluster/            # Owner: 吴昌骏
│   ├── task2-image-anomaly/      # Owner: 吴昌骏
│   ├── task3-weather-forecast/   # Owner: 林绍宁
│   ├── task4-thyroid/            # Owner: 林绍宁
│   └── extension-cross-modal/    # Owner: 林绍宁（拓展一，无代码分析短文，已完成；仅 README）
├── shared/                       # 预留公共工具（当前为空，见 shared/README.md）
├── report/                       # 课程报告工程
│   ├── course-report.tex         # 主文件（仅吴昌骏整合修改）
│   ├── sections/                 # taskN.tex 由对应 owner 维护
│   ├── figures/taskN/            # 最终报告图（对应 owner 写入）
│   ├── bib/                      # 参考文献（公共，先到先得，冲突由整合人处理）
│   ├── styles/ fonts/            # 模板样式与字体（不要改）
│   └── 模板使用说明.md
└── data/                         # 数据占位（raw/processed/external 均被忽略）
    └── README.md
```

所有权细则（谁能写哪个路径）见 [docs/task-division.md](task-division.md)。

## 3. 任务目录内部约定

每个 `tasks/<task>/` 代码落地后按下述结构组织（可裁剪，但不得引入跨任务依赖）：

```text
tasks/<task>/
├── README.md                 # 任务入口：目标、数据前置、环境、一键运行命令、结果摘要、实验日志
├── requirements.txt          # 任务级依赖（固定版本；避免跨任务环境冲突）
├── configs/                  # 实验配置（YAML 或 JSON，一实验一份）
├── src/                      # 模块化代码（或 scripts/；入口脚本必须支持从仓库根目录运行）
├── results/
│   └── <exp_id>/             # 每个实验一个目录（规范见第 4 节）
├── figures/                  # 探索性/中间图（可重建）
└── report_assets/
    └── summary.md            # 最佳实验摘要：exp_id、核心指标表、最终图路径、结论要点
```

- 报告用最终图另存（或复制）到 `report/figures/taskN/`，使用矢量 PDF 优先。
- 入口脚本约定：每个任务至少提供"训练/拟合 → 评估 → 写出 metrics.json"的端到端入口，例如 `python -m src.run --config configs/<exp>.yaml`（具体命名由 owner 在任务 README 固定）。
- Notebook 仅作为探索工具，**最终结果必须能从脚本复现**；notebook 不参与最终结果生成。

## 4. 实验与结果落盘规范

### 4.1 `exp_id` 命名

`YYYYMMDD-HHMM_<短横线描述>`，例如：

- `20261222-1530_rgbhist-kmeans`
- `20261223-1015_resnet18-kmeans-pca`
- `20261222-2000_persistence-baseline`

`exp_id` 一经用于测试集评估，不可复用或覆盖；改动即新 `exp_id`。

### 4.2 结果目录

```text
tasks/<task>/results/<exp_id>/
├── config.json       # 本次运行完整配置（含 seed、数据划分、超参、特征/模型设置）
├── metrics.json      # 评测指标（字段见下）
├── run.log           # 运行日志（stdout/stderr 摘要、耗时、环境/硬件）
└── predictions.*     # 可选：聚类标签、异常分数、预测值等，便于复核
```

### 4.3 `metrics.json` 最小字段

```json
{
  "task": "task1-cluster",
  "exp_id": "20261222-1530_rgbhist-kmeans",
  "created_at": "2026-12-22T15:30:00+08:00",
  "seed": 42,
  "git_commit": "<完整或短 commit sha>",
  "data": {"dataset": "Cluster", "n_train": 0, "n_test": 0},
  "config": {"feature": "...", "model": "...", "key_hyperparams": "..."},
  "metrics": {"acc": 0.0, "nmi": 0.0, "ari": 0.0, "silhouette": 0.0},
  "runtime_sec": 0.0,
  "notes": ""
}
```

> 上面是格式示例，数值无意义。具体必报指标见 `docs/experiment-protocol.md` 对应任务。

### 4.4 结果提交规则

- `results/<exp_id>/` 中的 `config.json`、`metrics.json`、`run.log` 与小型 `predictions.*`（单个 < 5 MB）**提交入库**。
- 模型权重（`*.pt / *.pth / *.ckpt / *.pkl / *.joblib` 等）**不入库**，由代码 + 固定 seed 重建；确需入库的派生索引须在 PR 说明并经另一名成员同意。
- 已评估过测试集的实验，任何超参/阈值/特征变化都新建 `exp_id`，保留旧目录。

## 5. 环境与依赖约定

- Python 3.11+（本机已验证 3.13 可用；以各任务 `requirements.txt` 为准）。
- 每个任务独立 `requirements.txt`，在任务 README 写清安装命令；推荐独立 venv（如 `.venv/`，已 gitignore）。
- 允许使用预训练模型/外部权重（任务 1、2 等），但必须记录：模型名、权重版本/来源、是否离线缓存、是否在课程数据上继续训练（禁止使用标签）。
- 如后续引入外部服务/API，密钥一律走环境变量（`.env` 已忽略；可提交 `.env.example` 仅含变量名），不得写入代码/日志/报告。拓展一为无代码分析短文，不引入新依赖。
- 记录硬件与耗时：CPU/GPU 型号、显存、单次实验耗时（用于报告"实验环境"与成本分析）。

## 6. `shared/` 共享规则

- 目前为**空**。只有当两个及以上任务出现"真正重复且稳定"的工具函数（如通用随机种子设置、图像读取缓存）时，才允许加入 `shared/`。
- 流程：任一人提出 PR（写清复用点与接口）→ 另一人 Approve → 合并。禁止把任务特有逻辑放入 `shared/`。
- `shared/` 的任何改动必须同步跑通所有引用它的任务入口（PR 描述附验证记录）。

## 7. 报告接口

- 每个任务 owner 在 `tasks/<task>/report_assets/summary.md` 提供：
  1. 最佳 `exp_id` 与完整指标（含基线对比表）；
  2. 方法要点（3–6 条）与超参；
  3. 最终图/表的文件路径与生成命令；
  4. 结果分析要点（含失败案例/局限）。
- 报告章节写入 `report/sections/taskN.tex`（owner 独占），图放入 `report/figures/taskN/`。
- 整合人（吴昌骏）只修改 `report/course-report.tex` 与 `report/bib/`，按 `report_assets/summary.md` 合并，不替 owner 重写技术内容（排版修正除外）。

## 8. 数据路径约定

- 环境变量 `DM_DATA_ROOT`，缺省 `data/raw/DM_2026_Dataset`（相对仓库根目录解析）。
- 派生数据写到 `data/processed/<task>/...`，可由 `tasks/<task>/` 中的脚本重建；派生数据写明生成脚本与配置。
- 禁止修改 `data/raw/` 中任何文件；禁止把 `data/` 加入版本控制（`.gitignore` 已覆盖）。

## 9. Git 与大文件

- 单文件提交原则上 < 20 MB；仓库总大小保持轻量。
- 禁止提交：原始/派生数据、模型权重、缓存、`.env`、构建产物（LaTeX build、`__pycache__` 等）。
- 报告模板自带字体（`report/fonts/`，约 42 MB）属于已声明的例外，已入库，不要重复复制。

## 10. 当前阶段与演进

- 2026-12-21：仅文档、目录骨架与报告模板；**没有任何源代码、实验或结果**。
- 代码落地顺序：先跑通各任务最小基线（E0）并写出第一份 `metrics.json`，再迭代改进。
- 若后续约定需要调整，在 `docs/decisions/` 新增 ADR 并更新本文件与 `AGENTS.md`。