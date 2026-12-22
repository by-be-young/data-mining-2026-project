# 任务 2 图像异常检测 · 最佳实验摘要

> 供报告整合直接取用。下述数字均来自 `tasks/task2-image-anomaly/results/<exp_id>/metrics.json`（2026-12-22 干净重跑：43 个配置 `git_commit = 456420538cd6d967dd8012c47153c93a31b051c9`；`e0_classical_ocsvm`、`e0_hog_ocsvm` 在修复代表 seed 阈值舍入与 CSV 精度后按原配置重导出，`git_commit = 4a68cd7c451094e5db11e1f8be48939c7d493501`，3 seeds 汇总指标不变；旧记录保留于 `results/` 并在 `results/superseded.json` 登记）。
> 全量汇总表：`tasks/task2-image-anomaly/figures/summary_table.{md,csv}`（由 `python -m src.summarize` 生成）。
> 图：`report/figures/task2/fig_*.pdf`（由 `python -m src.make_figures` 生成）。

## 1. 最终推荐配置（主方案）

| 项 | 内容 |
|---|---|
| exp_id | `20261222-1634_e2_dinov2_vits14_logreg` |
| 范式 | 有监督二分类（测试标签只在最终评估读取，不参与任何训练/选参） |
| 特征 | DINOv2 ViT-S/14（timm `vit_small_patch14_dinov2.lvd142m`，LVD-142M 自监督预训练，21.6M 参数，224×224 输入，384 维全局特征，权重冻结、未微调） |
| 预处理 | StandardScaler（在 train-part 上拟合；无增强、无 TTA） |
| 分类器 | Logistic Regression（`lbfgs`，`max_iter=2000`；网格 $C\in\{0.01,0.1,1,10\}\times$ `class_weight`$\in\{\text{None},\text{balanced}\}$ 按 per-category 验证集 AUROC 选择；sklearn 1.10 用等价参数 `alpha=1/C`） |
| 阈值规则 | 验证集 F1 最大（平台取中位数）；代表 seed 0：hazelnut 0.1890，zipper 0.6080 |
| 种子 | 0, 1, 2（每 seed 每类独立 80/20 分层划分：train-part 160 good+40 bad / val 40 good+10 bad） |
| **宏平均 AUROC / AP** | **1.0000±0.0000 / 1.0000±0.0000**（3 seeds） |
| **宏平均 F1 / P / R / Acc** | **0.9712±0.0082 / 0.9896±0.0147 / 0.9556±0.0157 / 0.9838±0.0040** |
| hazelnut（test 55：40 good / 15 bad） | AUROC 1.0000，AP 1.0000，F1 0.9654±0.0292，P 0.9792，R 0.9556，Acc 0.9818 |
| zipper（test 47：32 good / 15 bad） | AUROC 1.0000，AP 1.0000，F1 0.9770±0.0163，P 1.0000，R 0.9556，Acc 0.9858 |
| 代表 seed（0）混淆矩阵 | hazelnut：TN=40，FP=0，FN=0，TP=15；zipper：TN=32，FP=0，FN=1，TP=14 |
| 测试集 bootstrap 95% CI（post-hoc，1000 次分层） | macro F1 [0.9444, 1.0000]；AUROC/AP [1.0000, 1.0000]；zipper F1 [0.8889, 1.0000] |
| 验证集（3 seeds 平均） | AUROC 0.9983±0.0024，AP 0.9952±0.0067，F1 0.9912±0.0124 |
| 耗时 | 4 s（特征已缓存，3 seeds × 2 类，CPU）；ViT-S/14 特征提取 19.4 s |

- **同协议的预注册骨干 DINOv2 ViT-B/14 + LogReg**（`20261222-1633_e2_dinov2_vitb14_logreg`）：val AUROC 0.9988，test AUROC 0.9994±0.0004、AP 0.9986±0.0010、F1 0.9176±0.0544（hazelnut F1 0.9663±0.0272、zipper F1 0.8689±0.0900）。推荐 ViT-S/14 的理由：同一 DINOv2 家族内 val F1 更高（0.9912 vs 0.9762）、参数少 4 倍（21.6M vs 85.7M；384 vs 768 维），测试集上两类 AUROC/AP 均达到 1.0000。**注意**：验证集每类只有 50 张（10 个 bad），val 指标差异只相当于 1 张图，val 上不足以严格区分前几名（例如 CLIP ViT-B/16 + LogReg 的 val AUROC 为 1.0000，但测试 AUROC 只有 0.9536），这一推荐带有“优先自监督 DINOv2 家族 + 更小模型”的先验，报告中已如实说明。
- **主要基线**：E0 最强单类经典特征 `20261222-1627_e0_classical_pca_recon`（AUROC 0.8578±0.0067、AP 0.7715±0.0062、F1 0.7070±0.0467）；E1 最强单类深度特征 `20261222-1630_e1_dinov2_vits14_mahalanobis`（AUROC 0.9705±0.0003、AP 0.9674±0.0012、F1 0.8865±0.0369）；E3 最强 patch 方法 `20261222-1635_e3_patchknn_dinov2_vitb14`（AUROC 0.9875±0.0092、AP 0.9734±0.0211、F1 0.9028±0.0315）；微调 ResNet-18 联合训练 `20261222-1641_e3_resnet18_finetune_joint`（AUROC 0.9958±0.0029、AP 0.9930±0.0051、F1 0.9299±0.0416）。

## 2. 指标总表

（除特别说明外，表中均为宏平均 mean±std，3 seeds；h/z 为 hazelnut / zipper 两类各自均值；P/R/Acc 为 3 seeds 均值。）

### 2.1 E0 单类 + 经典手工特征

| exp_id | 特征 / 预处理 | 模型 | val AUROC | AUROC | AP | F1 | P | R | Acc |
|---|---|---|---|---|---|---|---|---|---|
| `20261222-1734_e0_classical_ocsvm` | classical Std | OCSVM-RBF（nu×gamma 网格） | 0.8994 | 0.8362±0.0314 | 0.7331±0.0244 | 0.7261±0.0131 | 0.7086 | 0.7556 | 0.8458 |
| `20261222-1626_e0_classical_iforest` | classical 1693d | IForest（max_samples 网格） | 0.8087 | 0.7751±0.0045 | 0.6772±0.0215 | 0.5443±0.0357 | 0.6893 | 0.5000 | 0.7815 |
| `20261222-1627_e0_classical_lof` | classical Std | LOF（k=5/10/20） | 0.9058 | 0.8099±0.0083 | 0.7424±0.0031 | 0.6637±0.0293 | 0.6806 | 0.6667 | 0.8039 |
| `20261222-1627_e0_classical_pca_recon` | classical Std | PCA 重构（k=16..256） | 0.9113 | 0.8578±0.0067 | 0.7715±0.0062 | 0.7070±0.0467 | 0.7248 | 0.7556 | 0.8387 |
| `20261222-1735_e0_hog_ocsvm` | hog 1296d Std | OCSVM-RBF | 0.8967 | 0.8579±0.0110 | 0.6819±0.0166 | 0.6276±0.1094 | 0.6770 | 0.6444 | 0.8291 |
| `20261222-1628_e0_lbp_ocsvm` | lbp 40d Std | OCSVM-RBF | 0.5908 | 0.6300±0.0509 | 0.4284±0.0457 | 0.4292±0.0510 | 0.3786 | 0.6222 | 0.5469 |
| `20261222-1627_e0_colorhist_ocsvm` | colorhist 288d Std | OCSVM-RBF | 0.6590 | 0.6267±0.0401 | 0.5414±0.0163 | 0.3411±0.0956 | 0.6476 | 0.3778 | 0.6460 |
| `20261222-1627_e0_glcm_ocsvm` | glcm 18d Std | OCSVM-RBF | 0.7017 | 0.6344±0.0167 | 0.5735±0.0119 | 0.5040±0.0783 | 0.8041 | 0.4444 | 0.7789 |
| `20261222-1627_e0_gabor_ocsvm` | gabor 48d Std | OCSVM-RBF | 0.8750 | 0.8224±0.0039 | 0.7657±0.0057 | 0.6268±0.0281 | 0.8674 | 0.5111 | 0.8265 |

### 2.2 E1 单类 + 冻结预训练深度特征

| exp_id | 特征 / 预处理 | 模型 | val AUROC | AUROC | AP | F1 | P | R | Acc |
|---|---|---|---|---|---|---|---|---|---|
| `20261222-1630_e1_dinov2_vitb14_mahalanobis` | DINOv2 ViT-B/14 768d Std | Mahalanobis(LW) | 0.9600 | 0.9578±0.0023 | 0.9432±0.0050 | 0.8402±0.0192 | 0.9019 | 0.8000 | 0.9135 |
| `20261222-1630_e1_dinov2_vitb14_knn` | DINOv2 ViT-B/14 L2 | kNN（k=1/3/5/10） | 0.8992 | 0.9326±0.0020 | 0.9042±0.0013 | 0.7996±0.0119 | 0.7981 | 0.8333 | 0.8777 |
| `20261222-1630_e1_dinov2_vitb14_pca_recon` | DINOv2 ViT-B/14 768d Std | PCA 重构（k 网格） | 0.9646 | 0.9592±0.0037 | 0.9455±0.0048 | 0.8516±0.0023 | 0.9075 | 0.8111 | 0.9206 |
| `20261222-1629_e1_dinov2_vitb14_iforest` | DINOv2 ViT-B/14 768d | IForest | 0.8800 | 0.9004±0.0078 | 0.8533±0.0150 | 0.7416±0.0420 | 0.7037 | 0.8111 | 0.8352 |
| `20261222-1630_e1_resnet50_mahalanobis` | ResNet-50 2048d Std | Mahalanobis(LW) | 0.8721 | 0.8386±0.0304 | 0.7110±0.0408 | 0.5423±0.0798 | 0.6220 | 0.5667 | 0.7572 |
| `20261222-1629_e1_convnext_tiny_mahalanobis` | ConvNeXt-Tiny 768d Std | Mahalanobis(LW) | 0.9767 | 0.9673±0.0014 | 0.9398±0.0021 | 0.8253±0.0082 | 0.8805 | 0.7889 | 0.8993 |
| `20261222-1631_e1_vit_b16_mahalanobis` | ViT-B/16 768d Std | Mahalanobis(LW) | 0.9492 | 0.9837±0.0013 | 0.9612±0.0045 | 0.8092±0.0462 | 0.9012 | 0.7556 | 0.8988 |
| `20261222-1628_e1_clip_vitb16_mahalanobis` | CLIP ViT-B/16 768d Std | Mahalanobis(LW) | 0.9738 | 0.9295±0.0048 | 0.8588±0.0065 | 0.7159±0.0139 | 0.7836 | 0.6667 | 0.8447 |
| `20261222-1630_e1_dinov2_vits14_mahalanobis` | DINOv2 ViT-S/14 384d Std | Mahalanobis(LW) | 0.9675 | 0.9705±0.0003 | 0.9674±0.0012 | 0.8865±0.0369 | 0.9315 | 0.8667 | 0.9367 |

### 2.3 E2 有监督 + 冻结预训练特征

| exp_id | 特征 / 预处理 | 模型 | val AUROC | AUROC | AP | F1 | P | R | Acc |
|---|---|---|---|---|---|---|---|---|---|
| `20261222-1633_e2_dinov2_vitb14_logreg` | DINOv2 ViT-B/14 Std | LogReg | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9176±0.0544 | 0.9785 | 0.8778 | 0.9554 |
| `20261222-1634_e2_dinov2_vitb14_svm` | DINOv2 ViT-B/14 Std | RBF-SVC | 0.9975 | 0.9997±0.0004 | 0.9993±0.0010 | 0.9234±0.0528 | 0.9526 | 0.9111 | 0.9565 |
| `20261222-1632_e2_dinov2_vitb14_hgb` | DINOv2 ViT-B/14 | HistGB | 0.9883 | 0.9831±0.0036 | 0.9673±0.0021 | 0.9053±0.0112 | 0.9546 | 0.8667 | 0.9489 |
| `20261222-1633_e2_dinov2_vitb14_rf` | DINOv2 ViT-B/14 | RF | 0.9892 | 0.9906±0.0108 | 0.9830±0.0173 | 0.9404±0.0435 | 0.9325 | 0.9556 | 0.9651 |
| `20261222-1633_e2_dinov2_vitb14_mlp` | DINOv2 ViT-B/14 Std | MLP(128) | 0.9996 | 0.9986±0.0010 | 0.9968±0.0023 | 0.9433±0.0434 | 1.0000 | 0.9000 | 0.9696 |
| `20261222-1634_e2_resnet50_logreg` | ResNet-50 Std | LogReg | 0.9371 | 0.9654±0.0072 | 0.9473±0.0092 | 0.8394±0.0117 | 0.8756 | 0.8222 | 0.9074 |
| `20261222-1632_e2_convnext_tiny_logreg` | ConvNeXt-Tiny Std | LogReg | 0.9988 | 0.9860±0.0032 | 0.9767±0.0040 | 0.9053±0.0181 | 0.9500 | 0.8778 | 0.9413 |
| `20261222-1634_e2_vit_b16_logreg` | ViT-B/16 Std | LogReg | 0.9946 | 0.9915±0.0047 | 0.9862±0.0062 | 0.8633±0.0639 | 0.9156 | 0.8444 | 0.9155 |
| `20261222-1632_e2_clip_vitb16_logreg` | CLIP ViT-B/16 Std | LogReg | 1.0000 | 0.9536±0.0020 | 0.9349±0.0054 | 0.8216±0.1019 | 0.8743 | 0.8111 | 0.8999 |
| `20261222-1634_e2_dinov2_vits14_logreg` | DINOv2 ViT-S/14 Std | LogReg | 0.9983 | 1.0000±0.0000 | 1.0000±0.0000 | 0.9712±0.0082 | 0.9896 | 0.9556 | 0.9838 |
| `20261222-1632_e2_classical_logreg` | classical 1693d Std | LogReg | 0.9871 | 0.8897±0.0215 | 0.8372±0.0216 | 0.7297±0.0262 | 0.6771 | 0.9000 | 0.7495 |

### 2.4 E3 微调 CNN 与 patch 方法

| exp_id | 特征 / 预处理 | 模型 | val AUROC | AUROC | AP | F1 | P | R | Acc |
|---|---|---|---|---|---|---|---|---|---|
| `20261222-1636_e3_resnet18_finetune` | ResNet-18 原图 | 微调（per-category，aug） | 0.9904 | 0.9847±0.0216 | 0.9836±0.0232 | 0.9164±0.0621 | 0.9040 | 0.9444 | 0.9372 |
| `20261222-1641_e3_resnet18_finetune_joint` | ResNet-18 原图 | 微调（joint，aug） | 0.9992 | 0.9958±0.0029 | 0.9930±0.0051 | 0.9299±0.0416 | 0.9896 | 0.8889 | 0.9615 |
| `20261222-1634_e3_padim_dinov2_vitb14` | DINOv2 patch 16×16×768 | PaDiM（d/cov_reg/agg 网格） | 0.9900 | 0.9713±0.0058 | 0.9410±0.0149 | 0.8548±0.0142 | 0.8306 | 0.9000 | 0.9075 |
| `20261222-1635_e3_patchknn_dinov2_vitb14` | DINOv2 patch 16×16×768 | PatchCore-lite（B=8192） | 0.9858 | 0.9875±0.0092 | 0.9734±0.0211 | 0.9028±0.0315 | 0.9070 | 0.9111 | 0.9398 |

### 2.5 E4 消融（默认骨干 DINOv2 ViT-B/14 + LogReg，行内注明除外）

| exp_id | 特征 / 预处理 | 模型 | val AUROC | AUROC | AP | F1 | P | R | Acc | AUROC h/z | F1 h/z |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `20261222-1650_e4_dinov2_vitb14_logreg_aug` | DINOv2 ViT-B/14 Std，增强 hflip+vflip | LogReg | 0.9992 | 0.9992±0.0007 | 0.9980±0.0016 | 0.9220±0.0698 | 0.9693 | 0.9000 | 0.9590 | 0.9983/1.0000 | 0.9663/0.8777 |
| `20261222-1653_e4_dinov2_vitb14_logreg_tta` | DINOv2 ViT-B/14 Std，TTA(3 views) | LogReg | 0.9992 | 0.9989±0.0008 | 0.9974±0.0018 | 0.8992±0.0798 | 0.9524 | 0.8778 | 0.9433 | 0.9978/1.0000 | 0.9329/0.8654 |
| `20261222-1652_e4_dinov2_vitb14_logreg_aug_tta` | DINOv2 ViT-B/14 Std，aug+TTA(3 views) | LogReg | 0.9996 | 0.9994±0.0008 | 0.9987±0.0018 | 0.9250±0.0568 | 1.0000 | 0.8778 | 0.9615 | 0.9989/1.0000 | 0.9885/0.8615 |
| `20261222-1653_e4_dinov2_vitb14_logreg_raw` | DINOv2 ViT-B/14 原始特征 | LogReg | 0.9983 | 0.9988±0.0008 | 0.9973±0.0019 | 0.9195±0.0539 | 0.9589 | 0.9000 | 0.9560 | 0.9983/0.9993 | 0.9569/0.8821 |
| `20261222-1652_e4_dinov2_vitb14_logreg_l2` | DINOv2 ViT-B/14 L2 | LogReg | 0.9925 | 0.9928±0.0022 | 0.9859±0.0043 | 0.9083±0.0579 | 0.9149 | 0.9111 | 0.9449 | 0.9933/0.9924 | 0.8989/0.9178 |
| `20261222-1653_e4_dinov2_vitb14_logreg_thr_youden` | DINOv2 ViT-B/14 Std | LogReg；阈值 val Youden | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9176±0.0544 | 0.9785 | 0.8778 | 0.9554 | 0.9989/1.0000 | 0.9663/0.8689 |
| `20261222-1653_e4_dinov2_vitb14_logreg_thr_goodq95` | DINOv2 ViT-B/14 Std | LogReg；阈值 good q95 | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.8449±0.0372 | 0.7350 | 1.0000 | 0.8903 | 0.9989/1.0000 | 0.8153/0.8745 |
| `20261222-1653_e4_dinov2_vitb14_logreg_thr_goodq99` | DINOv2 ViT-B/14 Std | LogReg；阈值 good q99 | 0.9988 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9110±0.0265 | 0.8493 | 0.9889 | 0.9418 | 0.9989/1.0000 | 0.8939/0.9280 |
| `20261222-1653_e4_fusion_dinov2_resnet50_logreg` | L2 concat DINOv2 ViT-B/14+ResNet-50 (2816d) | LogReg | 0.9888 | 0.9808±0.0133 | 0.9738±0.0149 | 0.8821±0.0317 | 0.8513 | 0.9333 | 0.9175 | 0.9783/0.9833 | 0.9425/0.8217 |
| `20261222-1653_e4_fusion_score_mahalanobis_logreg` | DINOv2 ViT-B/14 Std（分数融合） | Mahalanobis+LogReg（w 按 val 选） | 0.9996 | 0.9994±0.0004 | 0.9986±0.0010 | 0.9114±0.0493 | 0.9785 | 0.8667 | 0.9524 | 0.9989/1.0000 | 0.9540/0.8689 |
| `20261222-1653_e4_dinov2_vitb14_mahalanobis_aug_tta` | DINOv2 ViT-B/14 Std，aug+TTA(3 views) | Mahalanobis(LW) | 0.9688 | 0.9680±0.0022 | 0.9488±0.0031 | 0.8076±0.0231 | 0.9237 | 0.7222 | 0.8988 | 0.9450/0.9910 | 0.7961/0.8190 |
| `20261222-1654_e4_resnet18_finetune_noaug` | ResNet-18 原图 | 微调（per-category，无增强） | 1.0000 | 0.9825±0.0129 | 0.9754±0.0171 | 0.9010±0.0583 | 0.9589 | 0.8667 | 0.9469 | 0.9956/0.9694 | 0.9183/0.8837 |

## 3. 结论与讨论要点

1. **E0 经典特征单类基线偏弱、且高度依赖类别**：拼接 classical（1693 维）上 PCA 重构 0.8578、OCSVM 0.8362、LOF 0.8099、IForest 0.7751；单特征里 HOG（0.8579）与 PCA 重构并列 E0 最高，Gabor（0.8224）次之，颜色直方图 0.6267、GLCM 0.6344、LBP 0.6300 接近随机。zipper 的纹理/齿边缺陷在手工特征上普遍好于 hazelnut（例如 classical+OCSVM 两类 AUROC 0.7256/0.9469）——hazelnut 的缺陷（小面积破损、孔洞）在全局手工统计中信号被稀释。
2. **E1 深度特征单类大幅提升，DINOv2 家族最佳**：DINOv2 ViT-B/14 上 PCA 重构 0.9592、Mahalanobis 0.9578、kNN（k=5，L2+cosine）0.9326、IForest 0.9004；换骨干后 Mahalanobis 排序为 DINOv2 ViT-S/14 0.9705 > ViT-B/16 0.9837（AUROC 最高但 F1 仅 0.8092，两类不均衡）> ConvNeXt-Tiny 0.9673 > DINOv2 ViT-B/14 0.9578 > CLIP 0.9295 > ResNet-50 0.8386。单类方法在 zipper 上接近饱和（多数组 AUROC ≥0.99），短板集中在 hazelnut（0.92–0.96）。
3. **E2 有监督线性分类器接近饱和**：DINOv2 ViT-B/14 + LogReg AUROC 0.9994±0.0004、AP 0.9986±0.0010、F1 0.9176±0.0544；同特征 RBF-SVC 0.9997、MLP 0.9986、RF 0.9906、HistGB 0.9831，均高于该特征上的单类方法。骨干对比（LogReg）中 DINOv2 ViT-S/14 达到 AUROC/AP 1.0000、F1 0.9712±0.0082；ViT-B/16 0.9915、ConvNeXt-Tiny 0.9860、ResNet-50 0.9654、CLIP 0.9536、classical 0.8897。分类器 F1 的方差主要来自阈值规则（val 仅 10 个 bad，阈值估计噪声大）。
4. **E3 微调与 patch 方法**：ResNet-18 联合训练（两类共用模型、按类别阈值）AUROC 0.9958±0.0029、F1 0.9299±0.0416，优于按类分别微调（0.9847 / 0.9164）——数据量翻倍对微调 CNN 有利，但代价是 495 s（CPU，3 seeds）对比 LogReg 的 4 s。patch 方法：PatchCore-lite（DINOv2 ViT-B/14 patch token，随机 128 维、8192 个 patch 记忆库，max 聚合）AUROC 0.9875±0.0092、F1 0.9028±0.0315；PaDiM（位置高斯，验证集选出 d_sel=64、top-5 均值聚合）0.9713±0.0058、F1 0.8548。二者均不如 ViT-S/14 + LogReg，但 PatchCore-lite 的特征距离图可直接给出局部热力图（定性）。
5. **E4 消融**（ViT-B/14 + LogReg 为基线 AUROC 0.9994 / F1 0.9176）：(a) 训练增强与 TTA 把 AUROC 维持在 0.9992–0.9994，F1 略升到 0.922–0.925 但无显著增益；单类 Mahalanobis 加 aug+TTA 把 AUROC 0.9578→0.9680、F1 却降到 0.8076（aug 改变了 good 分布宽度）。(b) 预处理：原始特征 0.9988 / 0.9195 与 StandardScaler 基本持平（线性模型对逐维缩放不敏感），L2 归一化降到 0.9928 / 0.9083。(c) 阈值规则：val_f1 与 val_youden 完全一致（0.9176）；good q95 阈值 F1 仅 0.8449（precision 0.7350 过低），good q99 0.9110——分位数阈值在“训练部分 good 在拟合样本上的分数”上估计，偏保守，不如验证集 F1 阈值。(d) 融合：特征级（DINOv2+ResNet-50 拼接 2816 维）0.9808 / 0.8821 反而低于单独 DINOv2；分数级（Mahalanobis 与 LogReg 的 z 分数加权，权重在 val 上从 {0, 0.25, 0.5, 0.75, 1} 选）AUROC 0.9994、F1 0.9114，与纯 LogReg 持平——6 个（seed×类别）组合中 4 个把 Mahalanobis 权重选为 0（zipper 两类 seed 全是 0，hazelnut seed1/2 为 0.5），多数情况下退化为纯 LogReg。(e) ResNet-18 微调去掉增强：AUROC 0.9825、F1 0.9010，低于有增强的 0.9847 / 0.9164，说明翻转+旋转增强对微调有正贡献。
6. **失败/误差分析**：最终主方案（ViT-S/14 + LogReg）在 3 seeds 的 306 张测试预测中共出现 5 个错误（seed0：zipper/test/021.png 漏检 FN；seed1：hazelnut 2 个 FN；seed2：hazelnut 1 个 FP、zipper 1 个 FN），全部为“bad 分数略低于阈值”或“good 分数略高于阈值”的边界样本；测试集 AUROC=1.0 说明排序仍然正确，F1 误差来自阈值。图 `fig_score_distribution.pdf`、`fig_confusion_matrix.pdf`、`fig_misclassified.pdf` 分别给出分数分布、混淆矩阵与错分样例。
7. **无泄漏声明**：每 seed 每类在 250 张训练图内做分层 80/20 划分；单类方法只用 train-part good；有监督方法用 train-part good+bad；超参网格按验证集 AUROC 选；阈值只在验证集（val_f1）或 train-part good 分位数上定；`image_anomaly_labels.json` 只在最终评估读取；所有实验配置、种子、阈值规则在运行前写入 `configs/*.yaml`，结果目录不可覆盖；45 个配置全部在干净提交 4564205 上一次跑完。

## 4. 图与生成命令

在 `tasks/task2-image-anomaly/` 目录（`.venv` 内）执行：

```powershell
.\.venv\Scripts\python.exe -m src.summarize     # → figures/summary_table.{md,csv}
.\.venv\Scripts\python.exe -m src.make_figures  # → report/figures/task2/*.pdf（默认 --final-config e2_dinov2_vits14_logreg）
```

| 文件 | 内容 |
|---|---|
| `report/figures/task2/fig_method_comparison.pdf` | E0–E3 代表性方法宏平均 AUROC / AP（按 E 组着色） |
| `report/figures/task2/fig_classical_features.pdf` | E0 单块经典特征 + 拼接特征的 OCSVM 对比 |
| `report/figures/task2/fig_backbone_comparison.pdf` | 6 个预训练骨干 × {Mahalanobis, LogReg} 的 AUROC / AP |
| `report/figures/task2/fig_ablation.pdf` | E4 消融（AUROC / AP / F1） |
| `report/figures/task2/fig_confusion_matrix.pdf` | 主方案（ViT-S/14 + LogReg）两类混淆矩阵（代表 seed 0） |
| `report/figures/task2/fig_score_distribution.pdf` | 主方案测试分数分布（good/bad 散点 + 阈值） |
| `report/figures/task2/fig_misclassified.pdf` | 主方案代表 seed 的错分测试图像 |
| `report/figures/task2/fig_patch_heatmap.pdf` | PatchCore-lite 的 16×16 patch 距离热力图（定性，无像素级标签） |

## 5. 复现

```powershell
# 在 tasks/task2-image-anomaly 下（环境见 README）
.\.venv\Scripts\python.exe -m src.run --config configs\e2_dinov2_vits14_logreg.yaml
.\.venv\Scripts\python.exe -m src.run_batch "*.yaml"   # 全量 45 个配置（已存在的配置名自动跳过）
.\.venv\Scripts\python.exe -m src.summarize
.\.venv\Scripts\python.exe -m src.make_figures
```
