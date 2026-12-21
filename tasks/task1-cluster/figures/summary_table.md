| exp_id | config | feature | preprocess | algorithm | dim | ACC | NMI | ARI | Silhouette | CH | DB | stability |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261221-2049_e0_pixel32_l2_kmeans | e0_pixel32_l2_kmeans | pixel32 | L2 | KMeans(n_init=20) | 3072 | 1.0000 | 1.0000 | 1.0000 | 0.6138 | 1126.5 | 0.7227 | 1.0000 |
| 20261221-2050_e0_pixel32_pca50_kmeans | e0_pixel32_pca50_kmeans | pixel32 | Std->PCA50->L2 | KMeans(n_init=20) | 50 | 1.0000 | 1.0000 | 1.0000 | 0.8332 | 900.0 | 0.6423 | 1.0000 |
| 20261221-2050_e1_colorhist_kmeans | e1_colorhist_kmeans | colorhist | L2 | KMeans(n_init=20) | 288 | 1.0000 | 1.0000 | 1.0000 | 0.8873 | 1237.8 | 0.5089 | 1.0000 |
| 20261221-2050_e1_gabor_kmeans | e1_gabor_kmeans | gabor | Std->L2 | KMeans(n_init=20) | 48 | 1.0000 | 1.0000 | 1.0000 | 0.9083 | 2547.0 | 0.4240 | 1.0000 |
| 20261221-2050_e1_glcm_kmeans | e1_glcm_kmeans | glcm | Std->L2 | KMeans(n_init=20) | 18 | 0.9267 | 0.9262 | 0.8651 | 0.8684 | 4324.9 | 0.3972 | 1.0000 |
| 20261221-2050_e1_handcrafted_kmeans | e1_handcrafted_kmeans | handcrafted | Std->L2 | KMeans(n_init=20) | 1690 | 1.0000 | 1.0000 | 1.0000 | 0.7865 | 508.0 | 0.7970 | 1.0000 |
| 20261221-2050_e1_hog_kmeans | e1_hog_kmeans | hog | L2 | KMeans(n_init=20) | 1296 | 1.0000 | 1.0000 | 1.0000 | 0.7614 | 746.7 | 0.7575 | 1.0000 |
| 20261221-2050_e1_lbp_kmeans | e1_lbp_kmeans | lbp | L2 | KMeans(n_init=20) | 40 | 1.0000 | 1.0000 | 1.0000 | 0.9384 | 7620.3 | 0.3231 | 1.0000 |
| 20261221-2050_e2_clip_vitb16_kmeans | e2_clip_vitb16_kmeans | clip_vitb16 | L2 | KMeans(n_init=20) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.8626 | 758.5 | 0.5930 | 1.0000 |
| 20261221-2050_e2_convnext_tiny_kmeans | e2_convnext_tiny_kmeans | convnext_tiny | L2 | KMeans(n_init=20) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.8805 | 796.0 | 0.6051 | 1.0000 |
| 20261221-2050_e2_dinov2_vitb14_kmeans | e2_dinov2_vitb14_kmeans | dinov2_vitb14 | L2 | KMeans(n_init=20) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 | 1.0000 |
| 20261221-2050_e2_dinov2_vits14_kmeans | e2_dinov2_vits14_kmeans | dinov2_vits14 | L2 | KMeans(n_init=20) | 384 | 1.0000 | 1.0000 | 1.0000 | 0.9168 | 1286.4 | 0.4668 | 1.0000 |
| 20261221-2050_e2_resnet50_kmeans | e2_resnet50_kmeans | resnet50 | L2 | KMeans(n_init=20) | 2048 | 1.0000 | 1.0000 | 1.0000 | 0.8778 | 866.1 | 0.5766 | 1.0000 |
| 20261221-2050_e2_vit_b16_kmeans | e2_vit_b16_kmeans | vit_b16 | L2 | KMeans(n_init=20) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.8990 | 1021.2 | 0.5078 | 1.0000 |
| 20261221-2050_e3_dinov2_agglomerative_average_cosine | e3_dinov2_agglomerative_average_cosine | dinov2_vitb14 | L2 | Agglom(average,cosine) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 |  |
| 20261221-2050_e3_dinov2_agglomerative_ward | e3_dinov2_agglomerative_ward | dinov2_vitb14 | L2 | Agglom(ward,euclidean) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 |  |
| 20261221-2050_e3_dinov2_gmm_diag | e3_dinov2_gmm_diag | dinov2_vitb14 | L2 | GMM-diag | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 | 1.0000 |
| 20261221-2050_e3_dinov2_gmm_full_pca64 | e3_dinov2_gmm_full_pca64 | dinov2_vitb14 | L2->PCAW64 | GMM-full | 64 | 0.5913 | 0.6946 | 0.4620 | 0.0683 | 8.5 | 4.8780 | 0.3129 |
| 20261221-2050_e3_dinov2_gmm_full_pca64_nowhiten | e3_dinov2_gmm_full_pca64_nowhiten | dinov2_vitb14 | L2->PCA64->L2 | GMM-full | 64 | 1.0000 | 1.0000 | 1.0000 | 0.9328 | 1502.4 | 0.4460 | 1.0000 |
| 20261221-2050_e3_dinov2_overcluster18_ward_merge | e3_dinov2_overcluster18_ward_merge | dinov2_vitb14 | L2 | OverKMeans(k=18)+WardMerge | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 | 1.0000 |
| 20261221-2050_e3_dinov2_spectral_nn | e3_dinov2_spectral_nn | dinov2_vitb14 | L2 | Spectral-kNN(15) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 | 1.0000 |
| 20261221-2050_e3_dinov2_spectral_rbf | e3_dinov2_spectral_rbf | dinov2_vitb14 | L2 | Spectral-RBF | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9088 | 1100.9 | 0.5162 | 1.0000 |
| 20261221-2051_e4_dinov2_center_l2_kmeans | e4_dinov2_center_l2_kmeans | dinov2_vitb14 | Center->L2 | KMeans(n_init=20) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.9098 | 1090.9 | 0.5171 | 1.0000 |
| 20261221-2051_e4_dinov2_nol2_kmeans | e4_dinov2_nol2_kmeans | dinov2_vitb14 | - | KMeans(n_init=20) | 768 | 1.0000 | 1.0000 | 1.0000 | 0.7113 | 1111.0 | 0.5146 | 1.0000 |
| 20261221-2051_e4_dinov2_pca128_l2_kmeans | e4_dinov2_pca128_l2_kmeans | dinov2_vitb14 | L2->PCA128->L2 | KMeans(n_init=20) | 128 | 1.0000 | 1.0000 | 1.0000 | 0.9204 | 1251.5 | 0.4867 | 1.0000 |
| 20261221-2051_e4_dinov2_pca128_whiten_kmeans | e4_dinov2_pca128_whiten_kmeans | dinov2_vitb14 | L2->PCAW128 | KMeans(n_init=20) | 128 | 0.4345 | 0.3616 | 0.1458 | 0.0188 | 3.7 | 6.8423 | 0.0435 |
| 20261221-2051_e4_dinov2_pca64_l2_kmeans | e4_dinov2_pca64_l2_kmeans | dinov2_vitb14 | L2->PCA64->L2 | KMeans(n_init=20) | 64 | 1.0000 | 1.0000 | 1.0000 | 0.9328 | 1502.4 | 0.4460 | 1.0000 |
| 20261221-2051_e4_dinov2_pca64_whiten_kmeans | e4_dinov2_pca64_whiten_kmeans | dinov2_vitb14 | L2->PCAW64 | KMeans(n_init=20) | 64 | 0.6172 | 0.6966 | 0.4646 | 0.0725 | 8.7 | 4.8582 | 0.3103 |
| 20261221-2051_e4_fusion_dinov2_clip_l2_kmeans | e4_fusion_dinov2_clip_l2_kmeans | dinov2_vitb14+clip_vitb16(l2_concat) | L2 | KMeans(n_init=20) | 1536 | 1.0000 | 1.0000 | 1.0000 | 0.8986 | 962.5 | 0.5356 | 1.0000 |
| 20261221-2051_e4_fusion_dinov2_clip_pca128_whiten_kmeans | e4_fusion_dinov2_clip_pca128_whiten_kmeans | dinov2_vitb14+clip_vitb16(l2_concat) | L2->PCAW128 | KMeans(n_init=20) | 128 | 0.3860 | 0.3459 | 0.1240 | 0.0167 | 3.6 | 6.4800 | 0.0659 |
| 20261221-2051_e4_fusion_dinov2_resnet50_l2_kmeans | e4_fusion_dinov2_resnet50_l2_kmeans | dinov2_vitb14+resnet50(l2_concat) | L2 | KMeans(n_init=20) | 2816 | 1.0000 | 1.0000 | 1.0000 | 0.8968 | 980.4 | 0.5418 | 1.0000 |
