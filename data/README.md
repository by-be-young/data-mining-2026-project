# data/ — 数据目录（原始与派生数据一律不入库）

本目录只保留本说明文件；以下子目录均在 `.gitignore` 中，禁止提交：

| 子目录 | 用途 | 是否入库 |
|---|---|---|
| `data/raw/` | 课程原始数据（只读）：`data/raw/DM_2026_Dataset/` | 否 |
| `data/processed/` | 任务派生数据（特征、窗口、缓存等，可重建） | 否 |
| `data/external/` | 外部预训练权重/缓存等 | 否 |

## 标准路径

解压后的数据根目录（缺省 `DM_DATA_ROOT=data/raw/DM_2026_Dataset`）：

```text
data/raw/DM_2026_Dataset/
├── weather.csv
├── Cluster/{dataset/, cluster_labels.json}
├── Image_Anomaly_Detection/{hazelnut/, zipper/, image_anomaly_labels.json}
├── thyroid/{train-set.csv, test-set.csv}
├── FinanceQA/{agent_workspace/, evaluation_only/, ...}
├── 作业说明_2026.pdf
└── course-report-template.zip
```

## 获取与核对

- 下载链接、解压命令（PowerShell）、文件校验和、样本计数、字段说明与数据质量备注（weather 的 `-9999` 哨兵值/时间戳异常、thyroid 分布偏移与重复样本等）全部见 [`docs/data.md`](../docs/data.md)。
- 解压后按 `docs/data.md` 第 8 节"数据质量核查清单"核对。
- 原始数据不得修改；派生数据写到 `data/processed/<task>/` 并可由任务脚本重建。
- 所有代码通过环境变量 `DM_DATA_ROOT` 定位数据目录（缺省为相对仓库根目录的 `data/raw/DM_2026_Dataset`），禁止硬编码绝对路径。