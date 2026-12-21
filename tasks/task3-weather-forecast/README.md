# 任务 3　下一时刻 CO₂ 浓度预测

林绍宁 · [任务说明](../../docs/tasks/task3-weather-forecast.md) · [报告章节](../../report/sections/task3.tex)

## 环境与运行

在仓库根目录执行以下 PowerShell 命令。使用 Python 3.12，实测单线程 CPU 约 7 秒，无需 GPU。数据根目录默认为 `data/raw/DM_2026_Dataset`，也可通过 `DM_DATA_ROOT` 指定。目录下应有 weather.csv。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r tasks/task3-weather-forecast/requirements.txt
python tasks/task3-weather-forecast/src/run.py
```

一次运行完成拟合、评估并写入新实验目录。编号精确到分钟，同名目录不会覆盖。下列命令复核已提交的结果，复核新实验时替换最后的编号。

```powershell
python tasks/task3-weather-forecast/src/figures.py 20261221-2123_weather-forecast
python tasks/task3-weather-forecast/src/ablation.py 20261221-2123_weather-forecast
```

按时间去重后以 70/15/15 切分，只用训练段拟合标准化器。每个目标需要连续的 12×21 历史窗口。排除断点、输入缺测和目标缺测，保留训练、验证、测试窗口 18268、3906、3879 个。误差单位为 ppm。

## 实验日志（2026-12-21）

本表各组共用 [20261221-2123_weather-forecast](results/20261221-2123_weather-forecast/metrics.json)，按验证 RMSE 选择提升树。RMSE 3.350 ppm，MAE 1.845 ppm，R² 0.9802。

| 组别 | 模型 | 验证 RMSE | 测试 RMSE | MAE | R² |
|---|---|---:|---:|---:|---:|
| E0 | 持续性 | 2.918 | 3.530 | 1.970 | 0.9780 |
| E0 | Ridge | 2.867 | 3.531 | 2.053 | 0.9780 |
| E1 | 提升树 | 2.705 | 3.350 | 1.845 | 0.9802 |
| E2 | MLP | 2.787 | 3.536 | 2.183 | 0.9779 |
| E3 | 一维卷积 | 2.813 | 3.435 | 1.894 | 0.9792 |
| E4 | 增量 Ridge | 2.775 | 3.413 | 1.933 | 0.9794 |
| E4 | 三模型均值 | 2.732 | 3.369 | 1.851 | 0.9799 |

网络取种子 42、43、44 的预测均值。各次测试 RMSE 的均值和总体标准差分别为 MLP 3.552 ± 0.075、CNN 3.451 ± 0.019。MLP 达到 35 轮上限仍未收敛。提升树在当前样本量下不抽样。测试集中相邻浓度变化至少 5 ppm 的 427 个窗口，MAE 达到 7.810 ppm。

E4 另做验证段消融。固定 Ridge 和验证窗口，训练历史前向填充比丢窗多保留 25 个样本，验证 RMSE 分别为 2.8666 和 2.8669。详见同目录 validation_ablation.json。这项补充分析不改变已冻结的测试方案。

报告图位于 `report/figures/task3/evaluation.pdf`，在仓库根目录执行 `python tasks/task3-weather-forecast/src/figures.py 20261221-2123_weather-forecast` 重新生成。
