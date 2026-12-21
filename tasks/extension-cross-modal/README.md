# 拓展一：跨模态异常检测（已选定，暂不做）

| 项 | 内容 |
|---|---|
| 状态 | **DEFERRED（暂不做，有余力再做）**（见 [`ADR-0003`](../../docs/decisions/0003-extension-choice.md)） |
| Owner | 林绍宁（@Derawaze）；吴昌骏复核与合入 |
| 分支（若启动） | `ext-cross-modal` |
| 上下文包 | [`docs/tasks/extension-cross-modal.md`](../../docs/tasks/extension-cross-modal.md) |
| 数据 | 复用任务 2（`Image_Anomaly_Detection/`）与任务 4（`thyroid/`）的已冻结结果 |

> **当前不要在此目录写文件或写代码。** 拓展一为无代码分析短文；只有 ADR-0003 启动条件全部满足且两人确认有余力时才启动。

## 说明

- 成果为 `report/sections/extension.tex`（约 1–2 页），参考文献经吴昌骏合入 `report/bib/`。
- 不写代码，不改动任务 2、4 的代码、结果与章节，只引用其最终 `report_assets/summary.md` 与 `metrics.json`。
- 本组不选做拓展二 FinanceQA Agent。
- 若启动：更新本 README、`docs/status.md` 与 `report/sections/extension.tex`；完成后开 PR 请吴昌骏 Review。
- 目录当前仅保留本 README（无代码）。

## 下一步

- [ ] 暂不启动；先完成 4 个必做任务主结果与报告核心章节
- [ ] 12/25 12:00 按 ADR-0003 检查是否有余力启动（默认不做）
- [ ] 若启动：更新本 README 与 `docs/status.md`，写 `report/sections/extension.tex`
- [ ] 若不做：整合报告时删除拓展章节，不影响必做评分