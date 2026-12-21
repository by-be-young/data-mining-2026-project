# 任务 4　甲状腺无监督异常检测

林绍宁 · [任务说明](../../docs/tasks/task4-thyroid.md) · [报告章节](../../report/sections/task4.tex)

## 环境与运行

在仓库根目录执行以下 PowerShell 命令。使用 Python 3.12，实测单线程 CPU 约 1 秒，无需 GPU。数据根目录默认为 `data/raw/DM_2026_Dataset`，也可通过 `DM_DATA_ROOT` 指定。在根目录下解压出 thyroid/train-set.csv 和 thyroid/test-set.csv。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r tasks/task4-thyroid/requirements.txt
python tasks/task4-thyroid/src/run.py
```

一次运行完成拟合、评估并写入新实验目录。编号精确到分钟，同名目录不会覆盖。下列命令复核已提交的结果，复核新实验时替换最后的编号。

```powershell
python tasks/task4-thyroid/src/figures.py 20261221-2123_thyroid
```

固定种子 42，把 1839 条正常记录分成 1471 条拟合样本和 368 条校准样本。分数超过校准集 97.5% 分位数才算异常，精确阈值见 config.json。测试标签仅用于最终评估。

## 实验日志（2026-12-21）

本表各组共用 [20261221-2123_thyroid](results/20261221-2123_thyroid/metrics.json)，主模型预先固定为鲁棒 KDE。AUROC 0.9760，AP 0.8028，F1 0.7257。

| 组别 | 方法 | 阈值 | AUROC | AP | P | R | F1 | 准确率 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| E0 | 马氏距离平方 | 21.345 | .9722 | .7956 | .5490 | .8936 | .6802 | .9591 |
| E1 | 单类 SVM | -1.103 | .9756 | .7816 | .5944 | .9043 | .7173 | .9653 |
| E2 | LOF | 1.714 | .9446 | .6651 | .4844 | .6596 | .5586 | .9493 |
| E3 | 标准化 KDE | 13.273 | .9761 | .7897 | .6357 | .8723 | .7354 | .9695 |
| E4 | PCA | 3.927 | .6492 | .0762 | .1364 | .0319 | .0517 | .9431 |
| E5 | 鲁棒 KDE | 16.592 | .9760 | .8028 | .6212 | .8723 | .7257 | .9679 |

主模型的混淆矩阵按正常、患病排序为 `[[1789, 50], [12, 82]]`。标准化 KDE 在相同召回率下误报更少，鲁棒 KDE 的 AP 更高。阳性仅占 4.86%，全判正常也能达到 95.14% 准确率。剔除 56 条跨集合重复的正常记录后，主模型 F1 不变。

报告图位于 `report/figures/task4/evaluation.pdf`，在仓库根目录执行 `python tasks/task4-thyroid/src/figures.py 20261221-2123_thyroid` 重新生成。
