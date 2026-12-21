# 数据集事实清单与本地布局

> 所有统计均由原始压缩包直接解析得到（2026-12-21），未修改任何数据。
> 原始数据**不入库**；本文件是数据事实的唯一口径来源，代码与报告引用数据规模/异常时以此为准。

## 1. 获取与放置

- 下载地址（北航网盘）：<https://bhpan.buaa.edu.cn/link/AA29E06E1DF21C419D9A1F56FFB409B665>
- 原始压缩包：`DM_2026_Dataset.zip`，1,154,112,107 字节（约 1.07 GiB）
  - SHA256：`5183095f89db6ffef9854781c21d26337428a47f7aac7e2e3b287191a846e6d8`
- 解压后的**标准路径**（相对仓库根目录，全部被 `.gitignore` 忽略）：

```text
data/raw/
└── DM_2026_Dataset/
    ├── weather.csv
    ├── Cluster/
    │   ├── dataset/001.png … 600.png
    │   └── cluster_labels.json
    ├── Image_Anomaly_Detection/
    │   ├── image_anomaly_labels.json
    │   ├── hazelnut/{train/{good,bad}, test}/
    │   └── zipper/{train/{good,bad}, test}/
    ├── thyroid/
    │   ├── train-set.csv
    │   └── test-set.csv
    ├── FinanceQA/
    │   ├── README.md
    │   ├── TASK.md
    │   ├── 数据使用与作业完成流程.md
    │   ├── agent_workspace/
    │   └── evaluation_only/
    ├── 作业说明_2026.pdf                 # 要求摘要见 docs/requirements.md
    └── course-report-template.zip        # 报告模板已整理在 report/，无需再解压
```

- 所有代码统一通过环境变量 `DM_DATA_ROOT` 定位数据根目录，缺省为 `data/raw/DM_2026_Dataset`（相对仓库根目录）。**禁止硬编码绝对路径。**
- 压缩包内附带 `__MACOSX/`、`.DS_Store` 等 macOS 冗余项，读取时忽略。

### 解压命令（PowerShell，在仓库根目录执行）

```powershell
New-Item -ItemType Directory -Force data/raw | Out-Null
Expand-Archive -LiteralPath "<下载目录>\DM_2026_Dataset.zip" -DestinationPath data/raw -Force
$d = "data/raw/DM_2026_Dataset"
Expand-Archive -LiteralPath "$d\Cluster.zip" -DestinationPath $d -Force
Expand-Archive -LiteralPath "$d\Image_Anomaly_Detection.zip" -DestinationPath $d -Force
Expand-Archive -LiteralPath "$d\thyroid.zip" -DestinationPath $d -Force
Expand-Archive -LiteralPath "$d\FinanceQA.zip" -DestinationPath $d -Force
```

> 解压后务必核对下节的目录结构与数量；`Expand-Archive` 不会自动去掉压缩包内的 `__MACOSX`，不影响使用。

## 2. 原始归档校验和

| 文件 | 大小 | SHA256 |
|---|---|---|
| `DM_2026_Dataset.zip` | 1,154,112,107 B | `5183095f89db6ffef9854781c21d26337428a47f7aac7e2e3b287191a846e6d8` |
| `Cluster.zip` | 593.13 MB | `3a8b47857ebbe9ef814cfaa1f5b18c0e16253869dbb5dfe3df86e32f484581bb` |
| `Image_Anomaly_Detection.zip` | 474.89 MB | `8eae56c3fed9bf45ce352b5576f9261de235c4143ed7402d02929714ec91b87a` |
| `weather.csv` | 3.12 MB | `90728eb9d1be1070f4a35f39bdb38ab4dabf45eacaefbf28556eb2774193c6cb` |
| `thyroid.zip` | 0.08 MB | `154f0138392866c4e8c3a22bc4fb1dc7ab1788db439a5684d733a09d521d196f` |
| `FinanceQA.zip` | 5.96 MB | `6af1595973c903bbe7a3599daabd19618a1dc6c1ae56919b00dea74b5a82da00` |
| `course-report-template.zip` | 22.80 MB | `5b30b4ce029565fa42e06d2daf30dcdb40fece54a4ec25295a5e5f6b8e8127c0` |
| `作业说明_2026.pdf` | 0.67 MB | `2b2e34017bb4ea91d7838a5bfde19955304f3ca158b5c4be4d2c8161fc745d28` |

## 3. 任务 1：`Cluster/`（图像聚类）

- 图像：600 张 PNG，`dataset/001.png` … `dataset/600.png`（编号连续）。
- 类别：6 类，每类 100 张：`bottle`、`cable`、`leather`、`pill`、`tile`、`transistor`。
- 分辨率不统一（按类别固定）：

| 类别 | 分辨率 | 数量 |
|---|---|---|
| cable | 1024 × 1024 | 100 |
| leather | 1024 × 1024 | 100 |
| transistor | 1024 × 1024 | 100 |
| bottle | 900 × 900 | 100 |
| tile | 840 × 840 | 100 |
| pill | 800 × 800 | 100 |

- `cluster_labels.json`：`{"001.png": "transistor", "002.png": "leather", …}`，600 条，文件名 → 类别名。
- **使用边界**：标签仅在聚类完成后用于评估指标计算，禁止用于特征选择/调参/聚类过程（见 `docs/experiment-protocol.md`）。

## 4. 任务 2：`Image_Anomaly_Detection/`（图像异常检测）

- 2 个类别：`hazelnut`、`zipper`；全部图片为 1024 × 1024 PNG（共 602 张）。

| 类别 | 训练集 good | 训练集 bad | 测试集 good | 测试集 bad | 测试合计 |
|---|---|---|---|---|---|
| hazelnut | 200 | 50 | 40 | 15 | 55 |
| zipper | 200 | 50 | 32 | 15 | 47 |
| 合计 | 400 | 100 | 72 | 30 | 102 |

- 目录：`<类别>/train/good/`、`<类别>/train/bad/`、`<类别>/test/`。训练集标签直接来自子目录名。
- `image_anomaly_labels.json`：**只包含测试集 102 张**，格式：

```json
"hazelnut/test/001.png": {"original_category": "hazelnut", "label": "good"}
```

- **使用边界**：训练集（good/bad 目录）可用于训练与验证；`image_anomaly_labels.json` 仅用于最终测试评估，不得用于阈值/超参/模型选择。

## 5. 任务 3：`weather.csv`（时间序列预测）

- 26,200 行 × 22 列：`date` + 21 个数值列（其中 `CO2 (ppm)` 为预测目标，其余 20 列为输入指标）。
- 时间范围：`2020-01-01 00:10` → `2020-07-01 00:00`，标称采样间隔 10 分钟。
- 列名（原样）：

```text
date, p (mbar), T (degC), Tpot (K), Tdew (degC), rh (%), VPmax (mbar),
VPact (mbar), VPdef (mbar), sh (g/kg), H2OC (mmol/mol), rho (g/m**3),
wv (m/s), max. wv (m/s), wd (deg), rain (mm), raining (s),
SWDR (W/m²), PAR (µmol/m²/s), max. PAR (µmol/m²/s), Tlog (degC), CO2 (ppm)
```

- 单元格无空字符串，但存在缺失哨兵值 `-9999`（`<= -999` 判定）：

| 列 | 哨兵值个数 | 位置（0-based 行号，含首尾） |
|---|---|---|
| `CO2 (ppm)` | 34 | 连续块 7244–7277（`2020-02-20 07:30` 至 `13:00`） |
| `wv (m/s)` | 1 | 7245 |
| `max. PAR (µmol/m²/s)` | 10 | 17345–17346、20807、22526–22529、22674、24986、25840 |

- 时间戳异常（需在预处理中处理并在报告说明）：
  - 重复时间戳：第 19043 行与第 19044 行同为 `2020/5/12 6:00`（相邻行时间差 0 分钟）；
  - 缺失 100 分钟：第 21513 行 `2020/5/29 9:30` → 第 21514 行 `2020/5/29 11:10`（正常应为 10 分钟）。
- 有效 CO₂（剔除 ≤ -999 后）：26,166 个点，min 393.9 ppm，max 524.2 ppm，mean 426.54 ppm。
- 任务定义：输入过去 12 个时间点（2 小时）的**全部 21 个指标**，预测下一时间点的 `CO2 (ppm)`；输入窗口形状应为 12 × 21。

## 6. 任务 4：`thyroid/`（无监督疾病判断）

- `train-set.csv`：1,839 行 × 6 列（`feature_1` … `feature_6`），无标签；全部为正常样本。
- `test-set.csv`：1,933 行 × 7 列（`feature_1` … `feature_6`, `label`）：
  - `label=0.0`：1,839 个（正常）；
  - `label=1.0`：94 个（患病），阳性率 4.86%。
- 特征已近似标准化（训练集各特征均值约 0、标准差约 1）。
- 数据质量备注（探索阶段发现，供建模与报告分析使用）：
  - 测试集存在明显分布偏移/极端值：`feature_2` 训练集范围 [-0.204, 3.143]，测试集最大 22.537；
  - 测试集正常样本中有 56 行与训练集某行在 8 位小数精度上完全重复（疑似重复样本，评估时保持原样，不删除）。
- **使用边界**：`train-set.csv` 用于拟合；`test-set.csv` 的 `label` 只用于最终指标计算。

## 7. 拓展二数据（未选做，仅留档）：`FinanceQA/`

> 本组已选定拓展一（跨模态异常检测），不选做拓展二 FinanceQA Agent；以下数据事实仅作留档备查，不作为待办。

### 公司、划分与题量

| 公司 | CIK | 划分 | 题数 |
|---|---|---|---|
| Snowflake Inc. | 1640147 | train | 9 |
| Moderna, Inc. | 1682852 | train | 10 |
| ServiceNow, Inc. | 1373715 | train | 8 |
| NORFOLK SOUTHERN CORP | 702165 | train | 10 |
| **train 合计** | | | **37** |
| Palantir Technologies Inc. | 1321655 | test | 10 |
| ABBOTT LABORATORIES | 1800 | test | 9 |
| **test 合计** | | | **19** |

### 关键文件

| 路径（相对 `FinanceQA/`） | 说明 |
|---|---|
| `README.md`、`TASK.md`、`数据使用与作业完成流程.md` | 任务说明与流程（**开工前必读原文**） |
| `agent_workspace/data/finance.db` | SQLite 财务数据库（36,384,768 字节） |
| `agent_workspace/data/schema.md`、`business_rules.md` | 表结构与通用口径 |
| `agent_workspace/data/companies.json` | 公司、CIK、划分、题数 |
| `agent_workspace/data/filings/<CIK>/*.htm` | 9 份 SEC 10-K 年报 HTML |
| `agent_workspace/data/filings/README.md` | 年报目录（公司/报告期/文件） |
| `agent_workspace/train/questions.json`、`reference_answers.json` | 37 道训练题与参考答案 |
| `agent_workspace/test/questions.json` | 19 道测试题（无答案） |
| `agent_workspace/prompts/agent_system.txt` | 可修改的初始 system prompt |
| `agent_workspace/contracts/` | 固定输入/输出协议（**不得修改**） |
| `evaluation_only/` | 评测脚本、检查器 prompt、test 参考答案（**作答 Agent 不得读取**） |

### 9 份年报（报告期末，非提交日）

| 公司 | CIK | 报告期末 | 文件 |
|---|---|---|---|
| Palantir | 1321655 | 2024-12-31 | `pltr-20241231.htm` |
| ServiceNow | 1373715 | 2024-12-31 | `now-20241231.htm` |
| Snowflake | 1640147 | 2024-01-31 | `snow-20240131.htm` |
| Snowflake | 1640147 | 2025-01-31 | `snow-20250131.htm` |
| Moderna | 1682852 | 2023-12-31 | `mrna-20231231.htm` |
| Moderna | 1682852 | 2024-12-31 | `mrna-20241231.htm` |
| Abbott | 1800 | 2024-12-31 | `abt-20241231.htm` |
| Norfolk Southern | 702165 | 2023-12-31 | `nsc-20231231.htm` |
| Norfolk Southern | 702165 | 2024-12-31 | `nsc-20241231.htm` |

### 规则摘要

- train（4 家公司 37 题）可用于开发与优化；test（2 家公司 19 题）在方法固定后一次自动完成。
- 不得利用 test 参考答案或评分反馈设计方法；不得按 test 题号人工准备答案。
- 每题从同一初始 memory 与准备产物开始，题间状态不延续。
- 预测 JSON 数组仅要求 `question_id` 与 `answer`；工具日志另存；独立评测使用 `evaluation_only/evaluate.py`。
- 详细规则见 `FinanceQA/TASK.md` 与 `evaluation_only/评测说明.md`（仅留档；本组不选做拓展二，不执行）。

## 8. 数据质量核查清单（每个任务开工先跑）

- [ ] 文件数/行数与本文一致
- [ ] 任务 1：图像尺寸分布与类别计数
- [ ] 任务 2：train/test 目录计数、测试标签 JSON 条目数 = 102
- [ ] 任务 3：`-9999` 哨兵值、重复时间戳、100 分钟缺口已处理且写入配置
- [ ] 任务 4：train 无 label 列；test 标签分布 1839/94；极端值已检查
- [ ] 拓展二（未选做，仅留档备查）：`finance.db` 可打开、9 份年报存在、`companies.json` 题数吻合