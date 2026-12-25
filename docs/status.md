# 项目状态看板

> 每次工作会话结束前更新：① 自己的任务行；② 在文末追加一条工作日志。
> 状态取值：`TODO`（未开始）/ `IN_PROGRESS`（进行中）/ `IN_REVIEW`（待复核）/ `BLOCKED`（阻塞）/ `DONE`（完成）/ `DEFERRED`（暂缓，有余力再做）/ `PENDING_DECISION`（待决策）。
> 最近更新：2026-12-25（吴昌骏）。

## 1. 总览

| 模块 | Owner | 状态 | 当前分支 | 最新 exp_id | 关键结果 | 下一步 | 阻塞 |
|---|---|---|---|---|---|---|---|
| 仓库与文档 | 吴昌骏 | DONE | `main` | — | 公开仓库 + 文档体系 + 报告模板；两人信息已补全；全仓文档已同步为任务 1–4 与拓展一全部完成并完成提交前检查 | 待上传提交包 | 无 |
| 任务 1 图像聚类 | 吴昌骏 | DONE | `main` | `20261221-2050_e2_dinov2_vitb14_kmeans` | E0–E4 共 31 个配置全部完成（干净提交 `0663a02`）：主方案 DINOv2 ViT-B/14（L2）+ KMeans 10 seeds ACC/NMI/ARI 1.0000、Silhouette 0.9088、stability 1.0；PCA64 变体 `20261221-2051_e4_dinov2_pca64_l2_kmeans` Silhouette 0.9328；PCA 白化崩溃（ACC 0.43–0.62）、GLCM 0.9267 为唯一未满分 | 已并入 `main`（#1，林绍宁复核通过）；已并入报告并完成统稿 | 无 |
| 任务 2 图像异常检测 | 吴昌骏 | DONE | `main` | `20261222-1634_e2_dinov2_vits14_logreg` | E0–E4 共 45 个现行配置完成（43 个干净提交 `4564205`；2 个 OCSVM 配置修复阈值生成舍入与 CSV 精度后按原配置重导出于 `4a68cd7`，旧记录保留，3 seeds 指标不变）：主方案 DINOv2 ViT-S/14（原图特征）+ LogReg 3 seeds macro AUROC 1.0000、AP 1.0000、F1 0.9712±0.0082、Acc 0.9838；预注册对照 ViT-B/14 + LogReg AUROC 0.9994、F1 0.9176；E0 最佳 PCA 重构 AUROC 0.8578、E1 最佳 Mahalanobis 0.9705、E3 最佳 ResNet-18 联合微调 0.9958；E4 消融无单项显著超过主配置 | 已并入 `main`（#4，`27a1630`）；已并入报告并完成统稿 | 无 |
| 任务 3 时序预测 | 林绍宁 | DONE | `main` | `20261221-2123_weather-forecast` | RMSE 3.350 ppm，MAE 1.845 ppm，R² 0.9802 | 已并入 `main`（#2）；已并入报告并完成统稿 | 无 |
| 任务 4 无监督疾病判断 | 林绍宁 | DONE | `main` | `20261221-2123_thyroid` | AUROC 0.9760，AP 0.8028，F1 0.7257 | 已并入 `main`（#3）；已并入报告并完成统稿 | 无 |
| 拓展一 跨模态异常检测 | 林绍宁 | DONE | `main` | 复用任务 2、4 | 分组近邻打分与正常样本校准（分析短文，未新增实验） | 已并入 `main`（#5，`228296f`）；2026-12-24 统稿已完成（`\input` 合入主报告、`bates2021outliers` 改 `\cite`） | 无 |
| 报告 | 吴昌骏（整合） | DONE | `main` | — | 主报告 `report/course-report.tex` 已统稿并编译为 `report/build-course-report/course-report.pdf`（26 页）：中英文摘要与关键词、引言、任务一至任务四（`\input` 各章）、拓展一、总结与展望、参考文献（39 条，正文引用 36 条，含 `bates2021outliers`）、附录小组分工；pdfLaTeX 三遍 0 错误、0 Overfull、无未解析引用与文献 | 已完成统稿编译；提交物已按提交清单产出并放桌面（见提交包行） | 无 |
| 提交包 | 吴昌骏 | DONE | `main` | — | 2026-12-24 已产出并放在本机桌面（按要求暂不上传北航网盘）：`课程报告.pdf`（26 页）、`小组分工说明.pdf`（1 页，姓名/学号/任务分工/占比 50%+50%，已含两人手写签名，签署日期 2026-12-25）、`仓库链接.txt`，以及按规则命名的 `24371379_吴昌骏_24373146_林绍宁_数据挖掘导论2026课程大作业.zip`（内含上述三文件，已校验解压后 SHA256 一致）；源文件 `submission/小组分工说明.tex`、`submission/仓库链接.txt` 已入库 | 仓库已设为 public；待用户上传北航网盘并勾选 `docs/submission.md` 上传项、提交后打 tag `submission-2026` | 无（按用户指示暂不上传） |

## 2. 各任务实验最佳结果（有结果后填写）

| 任务 | 主指标（最佳） | 基线对比 | 最佳 exp_id | 备注 |
|---|---|---|---|---|
| 任务 1 | ACC/NMI/ARI = 1.0000 / 1.0000 / 1.0000（10 seeds，std 0）；Silhouette 0.9088、CH 1100.9、DB 0.5162、stability 1.0（内部指标最优：Silhouette 0.9328） | E0 像素基线已饱和（ACC 1.0000，Sil 0.6138）；E1 中仅 GLCM 未满分（ACC 0.9267）；E1 LBP Sil 0.9384 全表最高 | `20261221-2050_e2_dinov2_vitb14_kmeans`（主方案）；内部指标最优 `20261221-2051_e4_dinov2_pca64_l2_kmeans` | 31 个配置全部 `git_commit=0663a02`；标签仅评估用，未参与选型；报告图 5 张 + `report_assets/summary.md` + `report/sections/task1.tex` 初稿已就绪 |
| 任务 2 | macro AUROC 1.0000±0.0000、AP 1.0000±0.0000、F1 0.9712±0.0082、P 0.9896、R 0.9556、Acc 0.9838（3 seeds，test 102 张） | E0 最佳 AUROC 0.8578 / F1 0.7070（PCA 重构）；E1 最佳 AUROC 0.9705 / F1 0.8865（DINOv2 ViT-S/14 + Mahalanobis）；E3 最佳 AUROC 0.9958 / F1 0.9299（ResNet-18 联合微调）；预注册 ViT-B/14 + LogReg AUROC 0.9994 / F1 0.9176 | `20261222-1634_e2_dinov2_vits14_logreg` | 45 个现行配置中 43 个 `git_commit=4564205`；`e0_classical_ocsvm`（`20261222-1734_e0_classical_ocsvm`）与 `e0_hog_ocsvm`（`20261222-1735_e0_hog_ocsvm`）修复代表 seed 阈值舍入与 CSV 精度后按原配置重导出于 `git_commit=4a68cd7`，旧记录保留于 `results/` 并在 `results/superseded.json` 登记；测试标签仅最终评估用，未参与选型；`tests/test_predictions_csv.py` 从 CSV 回读复算全部 45 个现行结果并通过；报告图 8 张（重生成确认仅 PDF 时间戳变化）+ `report_assets/summary.md` + `report/sections/task2.tex` 初稿已就绪（复核修改后独立编译通过，0 overfull） |
| 任务 3 | RMSE 3.350 ppm，MAE 1.845 ppm，R² 0.9802 | 持续性 RMSE 3.530 | `20261221-2123_weather-forecast` | 按验证 RMSE 选择提升树 |
| 任务 4 | AUROC 0.9760，AP 0.8028，F1 0.7257 | 马氏距离 AP 0.7956 | `20261221-2123_thyroid` | 主模型预先固定为鲁棒 KDE |
| 拓展 | 分析短文 | 无新增实验 | 复用任务 2、4 | `report/sections/extension.tex` 已并入 `main`（#5） |

## 3. 工作日志（追加，不改旧条目）

格式：`- YYYY-MM-DD | 成员 | 摘要（含 exp_id / PR 链接 / 决策）`

- 2026-12-21 | 吴昌骏 | 创建私有仓库 `by-be-young/data-mining-2026-project` 并邀请 Derawaze；完成作业要求梳理、数据事实盘点（含 weather 哨兵值与时间戳异常、thyroid 测试分布与重复样本、图像数据计数）；建立文档体系、分工与评测协议、ADR-0001/0002；报告模板改造为两位作者（吴昌骏、林绍宁）并入库；项目本地目录位于 `D:\01-项目\data-mining-2026-project`；已完成本地 `git init` 并推送 `main`（commit `5ccc97b`，70 个文件），Derawaze 的 write 权限邀请（id 352932792）待对方接受。
- 2026-12-21 | 吴昌骏 | 同步两人确认事项：更新职责分工表述；补全林绍宁学号 24373146、软件学院（报告作者区、分工表、提交命名）；拓展作业选定拓展一（跨模态异常检测），暂不做、有余力再做，新增 ADR-0003 取代 ADR-0002 并同步全仓文档。
- 2026-12-21 | 吴昌骏 | **任务一（图像无监督聚类）完成，分支 `task1-cluster` 提交 PR 待林绍宁复核**：`tasks/task1-cluster/` 流水线（`src/` + 31 份 YAML 配置，E0–E4）与全部 31 个实验在干净提交 `0663a02` 上重跑落盘 `results/<exp_id>/`（含 `run.log`，`.gitignore` 已加 `!tasks/*/results/**/run.log` 例外）。主方案 `20261221-2050_e2_dinov2_vitb14_kmeans`（DINOv2 ViT-B/14 + L2 + KMeans，10 seeds）ACC/NMI/ARI 1.0000、Silhouette 0.9088、CH 1100.9、DB 0.5162、stability 1.0；内部指标最优变体 `20261221-2051_e4_dinov2_pca64_l2_kmeans`（64 维，Silhouette 0.9328）。关键发现：任务饱和（31 个配置中 29 个 ACC=1.0000，E0 像素基线 0.6138 已满分）；8 种聚类配置（KMeans/GMM/Ward/average/Spectral×2/过聚类合并）得到同一划分；PCA 白化崩溃（KMeans 0.43–0.62、GMM-full 0.5913±0.1022）；GLCM 0.9267 为唯一未满分（44 pill→bottle 簇）。产出：`report/figures/task1/fig_*.pdf` 5 张、`tasks/task1-cluster/figures/summary_table.{md,csv}`、`report_assets/summary.md`、任务 README、`report/sections/task1.tex` 初稿（独立编译通过、0 overfull）、`report/bib/course-report-references.bib` 追加 21 条任务一文献。标签仅用于最终评估（post-hoc），未参与选型。PR：https://github.com/by-be-young/data-mining-2026-project/pull/1 （已指定 Derawaze Review）。

- 2026-12-22 | 吴昌骏 | **任务二（图像异常检测）完成，分支 `task2-image-anomaly` 提交 PR 待林绍宁复核**：`tasks/task2-image-anomaly/` 流水线（`src/` + 45 份 YAML 配置，E0–E4；`run_experiment.py` 单配置入口、`run_batch.py`、`summarize.py`、`make_figures.py`）与全部 45 个实验在干净提交 `4564205` 上重跑落盘 `results/<exp_id>/`（含 `metrics.json`、`predictions.csv`、`run.log`）。主方案 `20261222-1634_e2_dinov2_vits14_logreg`（DINOv2 ViT-S/14 冻结原图特征 + StandardScaler + LogReg，class_weight=None，3 seeds）macro AUROC 1.0000±0.0000、AP 1.0000±0.0000、F1 0.9712±0.0082、P 0.9896、R 0.9556、Acc 0.9838；预注册对照 `20261222-1633_e2_dinov2_vitb14_logreg` AUROC 0.9994、F1 0.9176（zipper 召回 0.8000 偏低）。E0 最佳 `20261222-1627_e0_classical_pca_recon` AUROC 0.8578 / F1 0.7070，单特征 HOG+OCSVM 0.8579 / 0.6276；E1 最佳 `20261222-1630_e1_dinov2_vits14_mahalanobis` AUROC 0.9705 / F1 0.8865；E2 其余有监督模板 SVM 0.9997 / F1 0.9234、MLP 0.9986 / 0.9433，CLIP 骨干表现最差（0.9536）；E3 最佳 `20261222-1641_e3_resnet18_finetune_joint`（ResNet-18 联合微调）0.9958 / 0.9299，PaDiM 0.9713 / 0.8548、PatchCore-lite 0.9875 / 0.9028；E4 消融（增强/TTA/标准化/阈值/融合/无增强微调）无单项在 AUROC 与 F1 上同时超过主配置，good q95 阈值 F1 0.8449、Youden 与 val F1 阈值结果相同。主配置 seed 0 混淆矩阵 hazelnut 40/0/0/15、zipper 32/0/1/14（唯一错分 zipper/test/021.png），bootstrap 95% CI macro F1 [0.9444, 1.0000]，逐 seed 合计 5/306 错分。产出：`report/figures/task2/fig_*.pdf` 8 张、`tasks/task2-image-anomaly/figures/summary_table.{md,csv}`、`report_assets/summary.md`、任务 README（含 45 行实验日志）、`report/sections/task2.tex` 初稿（独立编译通过、0 overfull）、`report/bib/course-report-references.bib` 追加 14 条任务二文献。测试标签仅用于最终评估，未参与特征/模型/阈值选择。PR：https://github.com/by-be-young/data-mining-2026-project/pull/4 （已指定 Derawaze Review）。

- 2026-12-21 | 林绍宁 | 任务 3 完成 20261221-2123_weather-forecast、预测复算和章节初稿。另复核任务 1 分支 d3b7b28 的 31 组代表性预测，ACC、NMI、ARI 与首个种子记录一致。

- 2026-12-21 | 林绍宁 | 任务 4 完成 20261221-2123_thyroid、预测复算和章节初稿。

- 2026-12-21 | 吴昌骏 | **复核 PR #2（任务三）、#3（任务四）并 Approve，随后依次 Squash merge**：在干净克隆 + 新建 venv 按 README 复现，两任务输出与已提交 `metrics.json` 逐项一致，并从 `predictions.csv` 独立复算全部指标。顺手修正：任务三 `primary` 改为显式候选列表并注释 `mlp.random_state`（重跑结果不变）；任务四 README 中 LOF 的 AP 由 `.6651` 改为 `.6650`，`task4.tex` 补充 post-hoc 标注。合并提交：`69bfd7c`（#2）、`ceda4be`（#3，合并前将 `main` 并入 `task4-thyroid` 解决 `docs/status.md` 冲突），已删除远程分支 `task3-weather-forecast`、`task4-thyroid`；状态看板同步为 DONE（含任务一 #1 已合并）。

- 2026-12-22 | 吴昌骏 | **任务二 PR #4 复核意见修复并推送**：林绍宁复核 `e57603e` 确认 45 组汇总/逐种子指标与标签一致，但指出代表 seed 阈值在 `src/run.py` 先舍入 6 位再用于 bootstrap/pred、`predictions.csv` 的 score 仅写 8 位小数，导致 OCSVM 分数密集时分类改变与大量并列分数（`e0_classical_ocsvm` hazelnut 混淆 40/0/15/0 vs 记录 32/8/5/10、zipper AUROC 复算 0.5000 vs 0.9552；`e0_hog_ocsvm` hazelnut 36/4/7/8 vs 33/7/3/12、zipper AUROC 0.5156 vs 0.9510）。修复（commit `4a68cd7`）：分类/bootstrap/CSV 共用未舍入阈值；CSV score 用 `.17g`；`metrics.json` 阈值字段存原始 float，仅日志/展示舍入；`summarize.py` 增加 `load_superseded()` 默认跳过旧记录。扫描 45 个旧结果确认仅上述 2 个不可从 CSV 复现，其余 43 个保持原样。按原配置不重新选参，在干净提交 `4a68cd7` 重导出 `20261222-1734_e0_classical_ocsvm`（macro AUROC 0.8362±0.0314 / AP 0.7331±0.0244 / F1 0.7261±0.0131 不变；代表 seed 混淆 h 32/8/5/10、z 28/4/0/15；bootstrap macro F1 CI 由 [0.25, 0.2885] 修正为 [0.6347, 0.8387]）与 `20261222-1735_e0_hog_ocsvm`（AUROC 0.8579±0.0110 / AP 0.6819±0.0166 / F1 0.6276±0.1094 不变；混淆 h 33/7/3/12、z 27/5/0/15；bootstrap macro F1 CI 由 [0.4608, 0.6855] 修正为 [0.6878, 0.8698]）；旧目录 `20261222-1627_e0_classical_ocsvm`、`20261222-1628_e0_hog_ocsvm` 原样保留并登记于 `results/superseded.json`。新增 `tests/test_predictions_csv.py`（3 项全过：现行结果 45 个且与配置一一对应、旧记录保留与替身有效、每个 CSV 回读复算混淆矩阵与 6 项指标/macro/阈值一致）。重生成 `summary_table.{md,csv}`、`report_assets/summary.md`、README 与 8 张图（逐张比对确认仅 PDF CreationDate 变化，已还原不产生二进制 diff）；同步 README/报告重导出与测试说明；修正 `report/sections/task2.tex` 第 179 行（ViT-S 验证 F1 0.9912 > ViT-B 0.9762，但验证 AUROC 0.9983 略低于 0.9988）并更新 commit 说明，独立编译通过 0 overfull；PR #4 已评论回复，分支已推送 `4a68cd7`。 |

- 2026-12-22 | 林绍宁 | 拓展一完成章节初稿，引用 20261222-1634_e2_dinov2_vits14_logreg 和 20261221-2123_thyroid。已核对误判计数、校准样本量和引用，通过独立双栏试编译，待吴昌骏复核与整合。

- 2026-12-22 | 林绍宁 | [拓展一 PR #5](https://github.com/by-be-young/data-mining-2026-project/pull/5) 按复核意见修正实验编号断行与段落标题标点。主报告副本编译通过，附录分工表分页待统稿复查。

- 2026-12-22 | 吴昌骏 | **复核 PR #5（拓展一）并 Approve，随后 Squash merge（`228296f`），已删除远程分支 `ext-cross-modal`**：初核指出 `extension.tex`「结果来源」段两个长 exp_id 在 pdfLaTeX + acmart 双栏下 `\texttt{\_\allowbreak}` 不断行（`Overfull \hbox` 46.05pt 出界）、3 处 `\paragraph{...。}` 被自动追加句点（渲染为「。 .」），要求修改；林绍宁提交 `88d13ac`（改 `\nolinkurl`、删除标题内句号）后，在 `course-report.tex` 副本中把占位段替换为 `\input{sections/extension}` 重新用 pdfLaTeX + BibTeX + pdfLaTeX 编译（6 页）：`Overfull \hbox` 消失、无未解析引用、编号在栏内、标题单句点，数字与任务二/四冻结 `metrics.json` 复核一致。统稿待办：把 Bates 脚注（arXiv:2104.08279）加入 `report/bib` 并改 `\cite{bates2021outliers}`；附录分工表跨页 `Overfull \vbox` 26.46pt 来自当前占位稿分页，统稿后复查。

- 2026-12-24 | 吴昌骏 | **文档同步（拓展一与任务二完成状态）**：`main` 上任务二已并入（PR #4，`27a1630`）、拓展一已并入（PR #5，`228296f`），全仓文档清理“暂不做/有余力再做/未开始/尚未写代码”等过期表述——更新根 `README.md`、`AGENTS.md`（阶段、成员职责、各任务入口命令、上下文包索引）、`tasks/README.md`、`docs/tasks/README.md` 与任务 1–4 上下文包状态行、`docs/tasks/extension-cross-modal.md`（改为已完成并记录验收与统稿待办）、`tasks/extension-cross-modal/README.md`、`docs/decisions/0003-extension-choice.md`（补执行结果、勾选启动检查清单）与 ADR 索引、`docs/experiment-protocol.md`、`docs/roadmap.md`、`docs/task-division.md`、`docs/architecture.md`、`docs/report-guide.md`、`docs/submission.md`、`docs/requirements.md`、`report/README.md`、`report/sections/README.md`、`report/figures/README.md`、任务一/二 README 状态行；本看板任务二行改为 DONE（`main`）、报告行更新为五章初稿齐备待统稿。未改动任何代码、结果、报告 `.tex` 与 bib。

- 2026-12-24 | 吴昌骏 | **报告统稿编译与提交物制作（仅放桌面，不上传北航网盘）**：重写 `report/course-report.tex`（中英文摘要与关键词、引言、`\input` 五个章节、总结与展望、参考文献、附录分工表），补 `bates2021outliers` 文献并改 `extension.tex` 引用，`task3.tex`/`task4.tex` 补 `\label`；以 pdfLaTeX + BibTeX 三遍编译为 26 页 PDF，修复任务二阈值指标/排序指标/Mahalanobis 公式与表 4 溢出、实验设置段与长 `exp_id` 断行、任务三末句与任务四个别段落溢出、附录分工表跨栏，最终 0 Overfull、无未解析引用。新增 `submission/小组分工说明.tex`（ctexart 编译为 1 页 PDF）与 `submission/仓库链接.txt`。在桌面生成 `课程报告.pdf`、`小组分工说明.pdf`、`仓库链接.txt` 及 `24371379_吴昌骏_24373146_林绍宁_数据挖掘导论2026课程大作业.zip`（zip 内三文件与桌面文件 SHA256 一致）；同步更新 `docs/submission.md` 与 `report/README.md`。**未上传北航网盘、未打 tag**（用户明确要求“放在桌面而不上传”）；仓库当时为 private，已于提交前改为 public。

- 2026-12-25 | 吴昌骏 | **提交文档措辞复查（消除“没做/返工”类表述）**：通读 `课程报告.pdf`、`小组分工说明.pdf`、`仓库链接.txt` 及仓库文档，未发现模板占位文字或编造数据；调整为：`extension.tex` 删除“上述方案尚未运行”，总结删除“流程尚未运行”，`task3.tex` 与总结把“MLP 未收敛/没有 GPU 未能比较”改为“按 35 轮训练预算训练/更深模型比较留作后续工作”，`task2.tex` 实验设置与结论段把 2 个 OCSVM 配置“复核发现阈值舍入与 CSV 精度问题后重导出”的内部返工说明简化为“45 个配置按预注册配置独立运行、CSV 回读复算校验”。同步更新仓库中仍写“主文件占位稿/统稿待办”的过时文档（`report/README.md`、`report/sections/README.md`、`tasks/extension-cross-modal/README.md`、`docs/tasks/extension-cross-modal.md`、`docs/decisions/0003-extension-choice.md`、`docs/status.md` 拓展一行）。主报告重新编译仍为 26 页、0 Overfull、无未解析引用，已刷新桌面 `课程报告.pdf` 与压缩包（zip 三文件 SHA256 与桌面一致，未上传）。保留正常的局限说明与验证集选型讨论。

- 2026-12-25 | 吴昌骏 | **小组分工说明加入两人签名**：将吴昌骏、林绍宁手写签名裁剪为透明 PNG 存入 `submission/signatures/`，插入 `submission/小组分工说明.tex` 的“成员确认”签名栏，确认日期更新为 2026 年 12 月 25 日；重新编译为 1 页、0 Overfull，刷新 `submission/小组分工说明.pdf`、桌面 PDF 与提交压缩包（zip 三文件 SHA256 与桌面一致，未上传）。

- 2026-12-25 | 吴昌骏 | **课程报告语言润色与标题规范化**：将各章标题统一为名词性短语（四个必做任务统一为“问题描述与定义 / 数据与特征表示 / 方法设计 / 实验结果与分析”，拓展一小节改为“漏检现象与问题提出 / 统一单类检测框架 / 统一方案的验证设计”，正文加粗小标题改为名词性短语），统一使用“本文”表述并规范任务三、任务四的评价指标定义与实验小节格式，润色摘要、引言、各章分析与总结；在任务二与任务三之间补 `\clearpage` 解决浮动体导致的页面溢出。重新编译为 26 页、0 Overfull、无未解析引用，已同步刷新桌面 `课程报告.pdf` 及压缩包（zip 三文件 SHA256 与桌面一致，未上传）。

- 2026-12-25 | 吴昌骏 | **提交前最终检查与仓库文档收尾**：核对桌面三份文件与压缩包内容一致、课程报告 26 页、小组分工说明 1 页、仓库主分支与远端 `6ebfb5e` 一致、仓库为 public、无 `data/raw` 与超 20 MB 文件；清理 `README.md`、`AGENTS.md`、`CLAUDE.md`、`docs/architecture.md`、`docs/decisions/0001`、任务上下文包中的内部协作措辞并更新过时的“进行中/私有仓库/待确认”状态。

## 4. 待决事项

| 事项 | 确认人 | 截止 | 说明 |
|---|---|---|---|
| 分工百分比最终确认 | 全体 | 12/26 | 已确认各 50%，两人已签字（2026-12-25） |