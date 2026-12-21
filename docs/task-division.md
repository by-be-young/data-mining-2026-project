# 任务分工与协作规则

> 生效日期：2026-12-21。目标：两人并行推进 4 个必做任务 + 报告，**互不阻塞、互不冲突**。
> 分工百分比为拟定值，提交前按实际贡献确认（见第 7 节）。

## 1. 分工总表

| 成员 | GitHub | 职责 | 负责内容 | 占比（拟） |
|---|---|---|---|---|
| 吴昌骏 | `by-be-young` | 仓库与文档维护 / 报告整合 | 任务 1 图像聚类、任务 2 图像异常检测；仓库与文档治理；报告统稿、编译与最终提交；交叉复核任务 3、4 | 50% |
| 林绍宁 | `Derawaze` | 拓展一撰写（有余力再做） | 任务 3 时间序列预测、任务 4 无监督疾病判断；拓展一（跨模态异常检测，暂不做，有余力再做）；交叉复核任务 1、2 | 50% |

### 为什么按“数据模态”拆分

- 吴昌骏负责全部**图像任务**（任务 1、2）：共享视觉特征/预训练模型经验，但代码仍分目录独立。
- 林绍宁负责全部**表格/时序任务**（任务 3、4）：共享 sklearn/数值建模经验；拓展一（无代码分析短文，暂不做，有余力再做）由其撰写。
- 每人独占 2 个任务（各 25 分，权重对等），从数据、代码、实验到报告章节端到端负责，无需在同一文件上协作，最大限度减少互相等待。
- 报告只有一个整合人（吴昌骏），避免主 `.tex` 文件并发编辑冲突。

备选方案与取舍记录见 [ADR-0001](decisions/0001-repo-layout-and-ownership.md)。

## 2. 目录 / 文件所有权

| 路径 | Owner（唯一写者） | 另一成员权限 |
|---|---|---|
| `tasks/task1-cluster/**` | 吴昌骏 | 只读 + PR Review 评论 |
| `tasks/task2-image-anomaly/**` | 吴昌骏 | 只读 + PR Review 评论 |
| `tasks/task3-weather-forecast/**` | 林绍宁 | 只读 + PR Review 评论 |
| `tasks/task4-thyroid/**` | 林绍宁 | 只读 + PR Review 评论 |
| `tasks/extension-cross-modal/**` | 林绍宁（有余力再做） | 只读 + PR Review 评论 |
| `report/sections/task1.tex`、`task2.tex`；`report/figures/task1/`、`task2/` | 吴昌骏 | 只读 |
| `report/sections/task3.tex`、`task4.tex`、`extension.tex`；`report/figures/task3/`、`task4/`、`extension/` | 林绍宁 | 只读 |
| `report/course-report.tex`、`report/bib/**`、`report/README.md` | 吴昌骏（整合人） | Issue / PR 评论提议 |
| 根 `README.md`、`AGENTS.md`、`CLAUDE.md`、`.gitignore`、`docs/`（除 status.md 指定行） | 吴昌骏（仓库与文档维护） | Issue / PR 评论提议 |
| `docs/status.md` | 各任务 owner 更新自己的任务行；工作日志追加 | 冲突由吴昌骏合并处理 |
| `shared/**` | 无固定 owner | 新增需双方 Approve |
| 分工说明 PDF、最终提交压缩包 | 吴昌骏起草/打包 | 林绍宁复核确认 |

> 规则：**一个文件只有一个写者**。需要对方目录中的改动时，不直接动手，在 Issue 或 PR 评论中说明。

## 3. 分支与合并模型

| 分支 | 用途 | 唯一写者 | 生命周期 |
|---|---|---|---|
| `main` | 稳定主分支，始终可交付状态 | 吴昌骏（仅初始化与紧急文档修正）；其余只经 PR 合入 | 永久 |
| `task1-cluster` | 任务 1 开发/实验/章节 | 吴昌骏 | 任务完成并合并后删除 |
| `task2-image-anomaly` | 任务 2 开发/实验/章节 | 吴昌骏 | 同上 |
| `task3-weather-forecast` | 任务 3 | 林绍宁 | 同上 |
| `task4-thyroid` | 任务 4 | 林绍宁 | 同上 |
| `ext-cross-modal` | 拓展一（有余力再做，暂不启动） | 林绍宁 | 同上 |
| `taskN/<短描述>` | 从任务分支或 main 拉出的短期子分支 | 创建者 | 合并后删除 |
| `docs/<主题>` | 文档修改 | 提议者 | 合并后删除 |

规则：

1. 开工前 `git pull --rebase origin main`；每天结束前把任务分支推到远端备份。
2. 所有后续改动经 PR 合入 `main`：标题 `[taskN] <摘要>` 或 `[docs] <摘要>`；描述包含：改动内容、复现命令、关键指标与 `exp_id`、风险/待决问题。
3. 每个 PR 需要**非作者成员 Approve**（至少 1 人）；Squash Merge；合并后删除分支。紧急情况由另一名成员在 PR 写明原因并确认后合并。
4. 禁止 force-push `main`；禁止重写已推送的公共历史；自己的 feature 分支确需改写时仅用 `--force-with-lease`。
5. 同一分支同一时间只有一个写者；两人不得在不同分支同时修改同一文件后互相覆盖（谁发现冲突谁 rebase 并通知对方）。
6. 提交信息格式：`[taskN] <type>: <summary>`，`type ∈ {feat, exp, results, docs, fix, refactor, chore}`。例：`[task1] exp: add RGB hist KMeans baseline (E0)`。

## 4. 交叉复核（Cross Review）

- **吴昌骏** Review 林绍宁的 `task3-weather-forecast`、`task4-thyroid`（以及拓展一，若启动）。
- **林绍宁** Review 吴昌骏的 `task1-cluster`、`task2-image-anomaly`。
- Reviewer 只做评论 / Request Changes，**不往作者分支推提交**；作者负责修改并回复。
- 复核响应时限：正常 24 小时内；12/24 之后当日完成（最迟 12 小时）。
- Review 必查清单：
  - [ ] 按任务 README 命令可从干净状态复现（环境 + 数据前置 + 固定 seed）
  - [ ] 无测试标签/参考答案泄漏（见 `docs/experiment-protocol.md` 各任务边界）
  - [ ] 指标计算正确、测试集使用次数符合协议、`metrics.json` 字段完整
  - [ ] 报告章节中的数字/图与 `metrics.json`、结果文件一致
  - [ ] 图表可由脚本重新生成；无手工修饰数据
  - [ ] 未提交数据、权重、密钥、大文件

## 5. 报告分工

| 部分 | 初稿 | 复核 | 合并/整合 |
|---|---|---|---|
| 引言、总结与展望、分工说明 | 吴昌骏 | 林绍宁 | 吴昌骏 |
| 任务 1 章节（`report/sections/task1.tex`） | 吴昌骏 | 林绍宁 | 吴昌骏 |
| 任务 2 章节（`report/sections/task2.tex`） | 吴昌骏 | 林绍宁 | 吴昌骏 |
| 任务 3 章节（`report/sections/task3.tex`） | 林绍宁 | 吴昌骏 | 吴昌骏 |
| 任务 4 章节（`report/sections/task4.tex`） | 林绍宁 | 吴昌骏 | 吴昌骏 |
| 拓展一章节（`report/sections/extension.tex`，有余力再做） | 林绍宁 | 吴昌骏 | 吴昌骏 |
| 统稿、编译、格式与最终 PDF | 吴昌骏 | 林绍宁终校 | 吴昌骏 |

- 章节文件独占写入；`report/course-report.tex` 只由吴昌骏通过 `\input{sections/taskN}` 合并，两位不并发编辑同一 `.tex`。
- 每章按评分点组织：问题描述与定义 → 数据处理/特征表示 → 方法 → 实验结果与分析。
- 图路径：`report/figures/taskN/*.pdf`；引用时写相对路径，整合人检查编译。

## 6. 沟通、阻塞与任务转交

- 跨任务的决策/接口问题用 GitHub Issue，@对方；日常进度直接更新 `docs/status.md`。
- 超过半天无进展或有阻塞，立即在 `docs/status.md` 标注 `BLOCKED` 并在 Issue 写明需要的帮助。
- 节点检查：12/22、12/24 晚各一次同步（见 `docs/roadmap.md`）；拓展一默认不做，仅在 ADR-0003 启动条件全部满足且有余力时再启动。
- 若某成员因故无法继续：按**任务整体**转交 owner（改任务 README、`docs/status.md`、分支写者与 `docs/task-division.md`），不拆散单个任务的文件。

## 7. 分工说明（提交用）

提交要求为「姓名 + 百分比」的分工明细表 PDF。当前拟定为两人各 50%；12/26 统稿时按实际投入确认最终数字，由吴昌骏生成 PDF，林绍宁确认后随压缩包提交。

| 姓名 | 学号 | 负责内容 | 百分比（拟） |
|---|---|---|---|
| 吴昌骏 | 24371379 | 任务 1、任务 2；仓库治理；报告整合与提交 | 50% |
| 林绍宁 | 24373146 | 任务 3、任务 4；拓展一（有余力再做）；交叉复核 | 50% |

## 8. 冲突最小化规则（速查）

1. 只在 `tasks/<自己的任务>/` 与 `report/sections/taskN.*`、`report/figures/taskN/` 写文件。
2. 不动对方目录、不改 `report/course-report.tex` 与 `report/bib/`、不改 `docs/` 公共文档（除 status 自己的行）。
3. 任务之间零 import、零共享环境；不要"顺手"把别人的任务也改了。
4. 实验冻结后再写报告数字；12/24 18:00 前锁定必做任务主结果。
5. 每次提交前 `pull --rebase origin main`；小步提交，避免跨任务大杂烩 PR。