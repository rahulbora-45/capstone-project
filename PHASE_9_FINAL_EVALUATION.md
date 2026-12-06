# Phase 9 — Final Model Evaluation Report



## 1. Overview



Phase 9 evaluates the final 4-band, 2× multispectral super-resolution CNN trained during Phase 8.



The final model was evaluated on the complete held-out test set and compared against a bicubic interpolation baseline using identical LR/HR image pairs.



The objective was to measure reconstruction accuracy, structural similarity, band-wise performance, and improvements over conventional interpolation.



## 2. Evaluation Configuration



| Parameter | Value |

|---|---|

| Framework | PyTorch |

| Model | Final 4-band CNN |

| Checkpoint | `results/model_training/final/models/best_model.pth` |

| Best checkpoint epoch | 10 |

| Device | NVIDIA GeForce RTX 3050 Laptop GPU |

| Input channels | 4 |

| Output channels | 4 |

| Input dimensions | 128 × 128 |

| Output dimensions | 256 × 256 |

| Scale factor | 2× |

| Band order | B, G, R, NIR |

| Test samples | 5,386 |

| Test LR directory | `data/prepared/test/lr` |

| Test HR directory | `data/prepared/test/hr` |

| Normalization | Training-split statistics |



The held-out test set was not used for model training or validation.



## 3. Full Test-Set Evaluation



All 5,386 LR images were successfully matched with their corresponding HR reference images and evaluated.



### 3.1 Normalized-Space Metrics



| Metric | CNN Result |

|---|---:|

| MAE | 0.093888 |

| RMSE | 0.134765 |

| PSNR | 35.227902 dB |

| SSIM | 0.931044 |



### 3.2 Original Radiometric-Space Metrics



The predictions were converted back to the original radiometric scale using the training-derived normalization statistics.



| Metric | CNN Result |

|---|---:|

| MAE | 52.545235 |

| RMSE | 78.319965 |

| PSNR | 36.0026 dB |



### 3.3 Original Radiometric Per-Band MAE



| Band | MAE |

|---|---:|

| B | 34.335392 |

| G | 38.570884 |

| R | 52.810362 |

| NIR | 84.464302 |



### 3.4 Original Radiometric Per-Band RMSE



| Band | RMSE |

|---|---:|

| B | 47.407244 |

| G | 53.553589 |

| R | 72.779388 |

| NIR | 114.382139 |



## 4. Normalized Per-Band Results



### 4.1 MAE



| Band | MAE |

|---|---:|

| B | 0.116893 |

| G | 0.085792 |

| R | 0.065385 |

| NIR | 0.107481 |



### 4.2 RMSE



| Band | RMSE |

|---|---:|

| B | 0.161395 |

| G | 0.119118 |

| R | 0.090108 |

| NIR | 0.145552 |



### 4.3 SSIM



| Band | SSIM |

|---|---:|

| B | 0.897782 |

| G | 0.927715 |

| R | 0.952702 |

| NIR | 0.945977 |



### 4.4 Band-Wise Observations



- The red band achieved the lowest normalized MAE.

- The red band also achieved the highest SSIM.

- The blue band had the highest normalized MAE and lowest SSIM.

- NIR had the highest original radiometric MAE and RMSE.



These observations describe the evaluated test set and do not imply identical performance across every individual image.



## 5. Bicubic Baseline Comparison



The trained CNN was compared against bicubic interpolation using the same 5,386 LR inputs and HR reference images.



### Bicubic Configuration



- Interpolation mode: `bicubic`

- `align_corners=False`

- Upscaling factor: 2×

- Same LR inputs and HR targets

- Same normalized-space metrics



### 5.1 Overall Comparison



| Metric | CNN | Bicubic |

|---|---:|---:|

| MAE | 0.093888 | 0.107196 |

| RMSE | 0.134765 | 0.155487 |

| PSNR | 35.227902 dB | 33.980997 dB |

| SSIM | 0.931044 | 0.921755 |



### 5.2 Overall Improvement



| Metric | CNN Improvement |

|---|---:|

| MAE reduction | 12.41% |

| RMSE reduction | 13.33% |

| PSNR improvement | 1.246904 dB |

| SSIM improvement | 0.009289 |



The CNN achieved better overall results than bicubic interpolation across all four reported metrics.



## 6. Dataset-Wise Comparison



The test set contains samples from four source datasets.



### 6.1 MAE and RMSE



| Dataset | Samples | CNN MAE | Bicubic MAE | CNN RMSE | Bicubic RMSE |

|---|---:|---:|---:|---:|---:|

| ANJI | 324 | 0.135620 | 0.160528 | 0.195302 | 0.236859 |

| ARM | 2,244 | 0.077002 | 0.084636 | 0.115920 | 0.129262 |

| BAMBENW2 | 1,293 | 0.100344 | 0.125405 | 0.136275 | 0.172217 |

| ES-IC3XG | 1,525 | 0.104395 | 0.113623 | 0.148351 | 0.162604 |



### 6.2 PSNR and SSIM



| Dataset | CNN PSNR | Bicubic PSNR | CNN SSIM | Bicubic SSIM |

|---|---:|---:|---:|---:|

| ANJI | 32.691728 | 30.961506 | 0.926322 | 0.904368 |

| ARM | 36.797675 | 35.789615 | 0.901969 | 0.899992 |

| BAMBENW2 | 35.714685 | 33.622206 | 0.969650 | 0.954777 |

| ES-IC3XG | 33.044123 | 32.265388 | 0.942098 | 0.929474 |



### 6.3 Dataset-Wise Observations



- The CNN improved all four overall metrics in each of the four datasets.

- BAMBENW2 showed the strongest relative reductions in MAE and RMSE.

- ARM showed the smallest overall SSIM improvement.

- Performance varied across datasets, indicating differences in reconstruction difficulty.



## 7. Per-Band Bicubic Comparison



### 7.1 MAE



| Band | CNN | Bicubic | MAE Reduction |

|---|---:|---:|---:|

| B | 0.116893 | 0.134710 | 13.226% |

| G | 0.085792 | 0.098526 | 12.924% |

| R | 0.065385 | 0.073132 | 10.594% |

| NIR | 0.107481 | 0.122417 | 12.200% |



### 7.2 RMSE



| Band | CNN | Bicubic | RMSE Reduction |

|---|---:|---:|---:|

| B | 0.161395 | 0.187536 | 13.939% |

| G | 0.119118 | 0.137874 | 13.604% |

| R | 0.090108 | 0.103019 | 12.532% |

| NIR | 0.145552 | 0.166115 | 12.379% |



### 7.3 SSIM



| Band | CNN | Bicubic | Difference |

|---|---:|---:|---:|

| B | 0.897782 | 0.882788 | +0.014994 |

| G | 0.927715 | 0.917111 | +0.010604 |

| R | 0.952702 | 0.950182 | +0.002520 |

| NIR | 0.945977 | 0.936938 | +0.009039 |



All four bands improved in the overall per-band comparison.



However, isolated band-specific exceptions occurred in individual dataset-band combinations. Therefore, the overall improvements should not be interpreted as improvements in every band for every dataset.



## 8. Visual Inspection



Representative predictions were generated for all four datasets.



Each visualization compares:



1. Bicubic-upsampled LR input.

2. CNN super-resolution prediction.

3. HR reference target.



The visualizations include RGB composites and NIR grayscale views.



### Generated Visualizations



```text

results/model_evaluation/visualizations/ANJI_comparison.png

results/model_evaluation/visualizations/ARM_comparison.png

results/model_evaluation/visualizations/BAMBENW2_comparison.png

results/model_evaluation/visualizations/ES-IC3XG_comparison.png

```



These visualizations provide qualitative context for the numerical results. Visual inspection is complementary to quantitative evaluation and does not independently establish spectral or radiometric accuracy.



## 9. Evaluation Methodology



The following evaluation methodology was used:



- MAE measures average absolute reconstruction error. Lower values are better.

- RMSE measures the square root of mean squared reconstruction error. Lower values are better.

- PSNR measures reconstruction quality in decibels. Higher values are better.

- SSIM measures structural similarity. Higher values generally indicate better structural agreement.



### Metric Aggregation



- Overall results are arithmetic means of per-image metrics across the 5,386 test samples.

- They are not global pixel-weighted metrics.

- SSIM was calculated independently for each band, averaged across the four bands, and then averaged across images.

- PSNR uses the corresponding HR image's minimum-to-maximum range as its data range.

- Normalized-space and original radiometric-space metrics use different value scales and should not be directly compared.



### Baseline Fairness



The CNN and bicubic baseline used:



- The same test LR images.

- The same HR reference images.

- The same spatial output dimensions.

- The same normalized input and target data.

- The same metric calculations.



This ensures that the reported overall comparison is based on the same test samples and evaluation procedure.



## 10. Evaluation Artifacts



The following artifacts were generated during Phase 9.



### Numerical Results



```text

results/model_evaluation/

├── test_evaluation.json

├── bicubic_vs_cnn.json

└── full_test_bicubic_vs_cnn.json

```



### Visualizations



```text

results/model_evaluation/visualizations/

├── ANJI_comparison.png

├── ARM_comparison.png

├── BAMBENW2_comparison.png

└── ES-IC3XG_comparison.png

```



### Evaluation Scripts



```text

src/models/

├── evaluate_super_resolution.py

├── compare_bicubic_vs_cnn.py

├── compare_full_test_bicubic_vs_cnn.py

└── visualize_super_resolution.py

```



## 11. Conclusion



The final 4-band CNN was successfully evaluated on all 5,386 held-out test samples.



Compared with bicubic interpolation, the CNN achieved:



- 12.41% lower MAE.

- 13.33% lower RMSE.

- 1.246904 dB higher PSNR.

- 0.009289 higher SSIM.



The results indicate that the trained CNN provides better overall reconstruction metrics than bicubic interpolation on the evaluated test set.



The experiment demonstrates the effectiveness of the implemented 2× multispectral super-resolution approach under the tested dataset and configuration.



These results do not establish improvements for every individual dataset-band combination or guarantee improved performance in downstream applications such as NDVI analysis or land-cover classification. Such applications would require separate validation.



**Phase 9 — Model Evaluation: Complete.**
