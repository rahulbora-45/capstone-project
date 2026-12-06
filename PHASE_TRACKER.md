# Multispectral Satellite Image Super-Resolution
# Phase Tracker

## Project Goal

Develop a deep learning-based **2× super-resolution model for 4-band multispectral Sentinel-2 satellite imagery**.

The final model will take:

- **Input:** 10 m multispectral imagery
- **Input size:** `128 × 128`
- **Bands:** B, G, R, NIR
- **Target:** paired 5 m multispectral imagery
- **Target size:** `256 × 256`
- **Upscaling:** 2×

The objective is to improve spatial resolution while preserving spectral and radiometric fidelity for downstream applications such as land-cover classification and NDVI analysis.

---

## Phase Status

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Project Setup | ✅ Completed |
| Phase 2 | Data Extraction | ✅ Completed |
| Phase 3 | Data Verification | ✅ Completed |
| Phase 4 | Data Quality Audit | ✅ Completed |
| Phase 5 | Data Preprocessing | ✅ Completed |
| Phase 6 | Dataset Preparation | ✅ Completed |
| Phase 7 | Model Development | ✅ Completed |
| Phase 8 | Model Training | ✅ Completed |
| Phase 9 | Model Evaluation | ✅ Completed |
| Phase 10 | Final Analysis | ⏳ Pending |
| Phase 11 | Documentation & Finalization | ⏳ Pending |

---

# Phase 1 — Project Setup

**Status:** ✅ Completed

### Completed

- Project repository initialized.
- Project directory structure established.
- Python virtual environment configured.
- Required dependencies installed.
- Git and GitHub repository configured.
- Initial project documentation created.

---

# Phase 2 — Data Extraction

**Status:** ✅ Completed

### Completed

Extracted and organized the four datasets:

- ANJI
- ARM
- BAMBENW2
- ES-IC3XG

### Dataset inventory

| Dataset | TIFF Files |
|---|---:|
| ANJI | 4,624 |
| ARM | 31,718 |
| BAMBENW2 | 11,538 |
| ES-IC3XG | 17,644 |
| **Total** | **65,524** |

The extracted data contains the required 10 m and 5 m multispectral imagery.

---

# Phase 3 — Data Verification

**Status:** ✅ Completed

### Pair Verification

Verified that all indexed LR/HR pairs have corresponding files.

| Dataset | Valid Pairs |
|---|---:|
| ANJI | 2,312 |
| ARM | 15,859 |
| BAMBENW2 | 9,018 |
| ES-IC3XG | 8,822 |
| **Total** | **36,011** |

### Verification Results

- Expected pairs: **36,011**
- Existing pairs: **36,011**
- Missing pairs: **0**
- Duplicate LR files: **0**
- Duplicate HR files: **0**
- Duplicate LR/HR pairs: **0**

### Structural Verification

Representative structural validation confirmed:

- 10 m imagery: `128 × 128`
- 5 m imagery: `256 × 256`
- 4 bands per image
- 5 m spatial dimensions are exactly 2× the 10 m dimensions
- CRS information is present
- LR/HR spatial bounds match for verified pairs

Random samples from all four datasets also confirmed the expected `128 × 128 → 256 × 256` relationship.

Full structural opening of all 36,011 TIFF pairs was not performed because of the substantial processing time; file existence and index consistency were verified for the complete dataset, with structural checks performed on representative pairs and random samples.

---

# Phase 4 — Data Quality Audit

**Status:** ✅ Completed

A complete pixel-level quality audit was performed across all **36,011 images**.

### Global Pixel Statistics

| Band | Total Pixels | Negative | Zero | NaN | +Inf | -Inf |
|---|---:|---:|---:|---:|---:|---:|
| B | 144,539,648 | 39,067 | 29,663 | 0 | 0 | 0 |
| G | 144,539,648 | 9,190 | 7,001 | 0 | 0 | 0 |
| R | 144,539,648 | 40,500 | 52,042 | 0 | 0 | 0 |
| NIR | 144,539,648 | 9,566 | 89,198 | 0 | 0 | 0 |

### Global Statistics

| Band | Minimum | Maximum | Mean | Std |
|---|---:|---:|---:|---:|
| B | -285 | 15,654 | 330.95 | 196.31 |
| G | -257 | 14,668 | 508.41 | 230.70 |
| R | -302 | 14,650 | 527.91 | 318.17 |
| NIR | -215 | 13,350 | 2,239.60 | 766.19 |

### Quality Findings

- NaN pixels: **0**
- Positive infinity pixels: **0**
- Negative infinity pixels: **0**
- TIFF-level NoData value was not present.
- Negative and zero pixel values were observed.
- Negative/zero values were preserved rather than automatically removed because they could not be safely classified as NoData or corruption.
- IQR-based statistical screening was performed.
- IQR results were treated as statistical screening rather than proof of invalid data.

### Phase 4 Outputs

- `results/phase4/per_dataset_pixel_statistics.csv`
- `results/phase4/per_image_pixel_statistics.csv`
- `results/phase4/iqr_outlier_summary.csv`

---

# Phase 5 — Data Preprocessing

**Status:** ✅ Completed

### 5 m → 10 m Resampling

The 5 m reference imagery was resampled to the 10 m spatial grid using bilinear resampling.

### Configuration

- Source: 5 m imagery
- Target: 10 m grid
- Input size: `256 × 256`
- Output size: `128 × 128`
- Bands: 4
- Data type: `float32`
- CRS preserved
- Original values were not overwritten

### Resampling Results

| Dataset | Successful | Failed |
|---|---:|---:|
| ANJI | 2,312 | 0 |
| ARM | 15,859 | 0 |
| BAMBENW2 | 9,018 | 0 |
| ES-IC3XG | 8,822 | 0 |
| **Total** | **36,011** | **0** |

### Output

Resampled data was stored separately under:

`data/processed/resampled_05m_to_10m_final`

### Validation

All 36,011 generated files were validated for:

- 4 bands
- `128 × 128` dimensions
- `float32` data type
- valid CRS
- 10 m resolution
- finite pixel values

Pixel validation:

- Total pixels: **2,360,016,896**
- NaN: **0**
- +Inf: **0**
- -Inf: **0**

Negative values were preserved intentionally.

---

# Phase 6 — Dataset Preparation

**Status:** ✅ Completed

Phase 6 prepared the final model-ready dataset from all four source datasets.

## Dataset Split

A spatially grouped train/validation/test split was created using random seed `42`.

### Final Split

| Split | Pairs | Percentage |
|---|---:|---:|
| Train | 25,274 | 70.18% |
| Validation | 5,351 | 14.86% |
| Test | 5,386 | 14.96% |
| **Total** | **36,011** | **100%** |

### Spatial Groups

| Split | Spatial Groups |
|---|---:|
| Train | 1,274 |
| Validation | 273 |
| Test | 273 |
| **Total** | **1,820** |

Spatial leakage check: **PASS**

No spatial group was shared between train, validation, and test sets.

### Dataset-wise Split

| Dataset | Train | Validation | Test |
|---|---:|---:|---:|
| ANJI | 1,591 | 397 | 324 |
| ARM | 11,221 | 2,394 | 2,244 |
| BAMBENW2 | 6,455 | 1,270 | 1,293 |
| ES-IC3XG | 6,007 | 1,290 | 1,525 |
| **Total** | **25,274** | **5,351** | **5,386** |

---

## Training Normalization

Normalization statistics were calculated using the **training split only**.

Shared statistics were calculated from the training LR and HR imagery.

### Band Order

`B, G, R, NIR`

### Training Mean

```text
B   = 575.649242752074
G   = 905.3226258483389
R   = 1207.7928789200828
NIR = 2689.315863988595
```

### Training Standard Deviation

```text
B   = 293.7336973408132
G   = 449.58579242349714
R   = 807.6885239775344
NIR = 785.8497942488485
```

Normalization formula:

```text
normalized = (pixel - mean) / std
```

No clipping was applied.

Validation and test data were normalized using the same training-derived statistics.

---

## Model-Ready Dataset

The final model-ready dataset contains:

- 4-channel LR input
- 4-channel HR target
- normalized float32 TIFFs
- separate train/validation/test directories
- training-only normalization statistics

### Final Counts

| Split | LR | HR |
|---|---:|---:|
| Train | 25,274 | 25,274 |
| Validation | 5,351 | 5,351 |
| Test | 5,386 | 5,386 |
| **Total** | **36,011** | **36,011** |

Model-ready dataset validation:

**PASS**

- Expected pairs: 36,011
- Validated pairs: 36,011
- Failed pairs: 0

---

# Phase 7 — Model Development

**Status:** ✅ Completed

Phase 7 focused on designing, implementing, validating, and evaluating the 4-band multispectral super-resolution CNN using the final Phase 6 model-ready dataset.

## Completed

- Implemented a 4-band multispectral super-resolution CNN.
- Input bands: B, G, R, NIR.
- Input size: `128 × 128`.
- Output size: `256 × 256`.
- Implemented 2× spatial upscaling.
- Implemented residual blocks and PixelShuffle-based upsampling.
- Implemented L1 loss.
- Implemented PyTorch CPU training.
- Implemented training and validation loss monitoring.
- Implemented best-model checkpoint saving.
- Implemented test-set evaluation.
- Implemented MAE, RMSE, PSNR, and SSIM metrics.
- Implemented evaluation in normalized and original radiometric space.
- Implemented per-band evaluation.
- Generated and validated a 4-band 5 m prediction GeoTIFF.
- Completed a 3-epoch development run using the full Phase 6 training dataset.

## Model Configuration

- Framework: PyTorch
- Device: CPU
- Input channels: 4
- Output channels: 4
- Input tensor: `(4, 128, 128)`
- Output tensor: `(4, 256, 256)`
- Batch size: 4
- Learning rate: `1e-4`
- Loss: L1
- Model parameters: 484,740
- Upscaling factor: 2×

## Development Training Run

The development run used the full Phase 6 training and validation splits:

- Training samples: **25,274**
- Validation samples: **5,351**
- Test samples: **5,386**

### Training Results

| Epoch | Training Loss | Validation Loss |
|---|---:|---:|
| 1 | 0.238552 | 0.197748 |
| 2 | 0.189601 | 0.186061 |
| 3 | 0.183255 | 0.181112 |

The best development checkpoint was saved at **Epoch 3**, with a validation L1 loss of **0.181112**.

### Model Checkpoint

```text
results/model_training/models/best_model.pth
```

Training history:

```text
results/model_training/training_history.json
```

## Test Evaluation

The model was evaluated on the complete held-out test set containing **5,386 samples**.

### Normalized-Space Metrics

| Metric | Result |
|---|---:|
| MAE | 0.151009 |
| RMSE | 0.210208 |
| PSNR | 31.0878 dB |
| SSIM | 0.858077 |

### Original Radiometric-Space Metrics

| Metric | Result |
|---|---:|
| MAE | 85.418433 |
| RMSE | 125.299938 |
| PSNR | 31.6288 dB |

### Normalized Per-Band MAE

| Band | MAE |
|---|---:|
| B | 0.182657 |
| G | 0.136120 |
| R | 0.121431 |
| NIR | 0.163830 |

### Normalized Per-Band RMSE

| Band | RMSE |
|---|---:|
| B | 0.244224 |
| G | 0.185240 |
| R | 0.162068 |
| NIR | 0.225387 |

### Per-Band SSIM

| Band | SSIM |
|---|---:|
| B | 0.801576 |
| G | 0.865310 |
| R | 0.866573 |
| NIR | 0.898850 |

### Original Radiometric Per-Band MAE

| Band | MAE |
|---|---:|
| B | 53.652440 |
| G | 61.197463 |
| R | 98.078349 |
| NIR | 128.745477 |

### Original Radiometric Per-Band RMSE

| Band | RMSE |
|---|---:|
| B | 71.736811 |
| G | 83.281047 |
| R | 130.900536 |
| NIR | 177.120275 |

## Prediction Artifact

A representative prediction was generated from the held-out test set and saved as:

```text
results/model_evaluation/prediction_4band.tif
```

The prediction GeoTIFF was independently validated:

- File exists: **PASS**
- Bands: **4**
- Spatial dimensions: `256 × 256`
- Data type: `float32`
- CRS: `EPSG:32650`
- Spatial resolution: `5 m × 5 m`
- All prediction values finite: **PASS**

Prediction value range:

```text
Minimum: -3.0747695
Maximum:  3.6279116
```

The complete test evaluation results were saved to:

```text
results/model_evaluation/test_evaluation.json
```

## Phase 7 Completion Criteria

The following Phase 7 requirements have been completed:

- 4-band model architecture implemented: **PASS**
- 2× spatial upscaling implemented: **PASS**
- Model input/output dimensions verified: **PASS**
- Training pipeline verified: **PASS**
- CPU development training completed: **PASS**
- Best checkpoint saved and verified: **PASS**
- Full test-set evaluation completed: **PASS**
- Normalized-space metrics calculated: **PASS**
- Original radiometric-space metrics calculated: **PASS**
- Per-band metrics calculated: **PASS**
- Test prediction generated: **PASS**
- Prediction GeoTIFF independently validated: **PASS**
- Evaluation results saved: **PASS**

**Phase 7 is complete.**

---

# Phase 8 — Model Training

**Status:** ✅ Completed

Phase 8 completed the final 10-epoch training run of the 4-band multispectral super-resolution CNN using the Phase 6 model-ready training and validation splits.

## Final Training Configuration

- Framework: PyTorch
- Device: NVIDIA GeForce RTX 3050 Laptop GPU (CUDA; AC power)
- Model: Phase 7 4-band CNN
- Model parameters: **484,740**
- Training samples: **25,274**
- Validation samples: **5,351**
- Test samples: **5,386** (held out for Phase 9 evaluation)
- Batch size: **4**
- Epochs completed: **10**
- Optimizer: Adam
- Learning rate: `1e-4`
- Loss function: L1
- Random seed: `42`
- CPU threads: **4**
- DataLoader workers: **0**

## Final Training Results

| Epoch | Training Loss | Validation Loss |
|---|---:|---:|
| 1 | 0.111456 | 0.100318 |
| 2 | 0.099261 | 0.097962 |
| 10 | 0.092344 | 0.093761 |

- Completed epochs: **10 / 10**
- Best checkpoint epoch: **10**
- Best validation loss: **0.0937609095**
- Final training loss: **0.092344**
- Final validation loss: **0.0937609095**

Training and validation losses decreased over the run. The best checkpoint and training history were saved and independently checked for existence and epoch count.

## Phase 8 Outputs

Final trained model:

```text
results/model_training/final/models/best_model.pth
```

Training history:

```text
results/model_training/final/training_history.json
```

The recovery checkpoint `latest_checkpoint.pth` was retained locally and was not included in the Phase 8 GitHub results commit.

## Phase 8 Completion Criteria

- Final training configuration established: **PASS**
- Training performed on Phase 6 training split: **PASS**
- Validation performed on Phase 6 validation split: **PASS**
- 10 training epochs completed: **PASS**
- Best model checkpoint saved and verified: **PASS**
- Training history saved and verified: **PASS**
- Best checkpoint epoch and validation loss verified: **PASS**
- Final model and training history committed and pushed to `main`: **PASS**

**Phase 8 is complete.** The held-out test set remains reserved for Phase 9 final model evaluation.

---

# Phase 9 — Model Evaluation

**Status:** ✅ Completed

Phase 9 evaluated the final Phase 8 CNN checkpoint on the complete held-out test set and compared its performance against bicubic interpolation.

## Evaluation Configuration

| Parameter | Value |
|---|---|
| Model checkpoint | `results/model_training/final/models/best_model.pth` |
| Best checkpoint epoch | 10 |
| Device | NVIDIA GeForce RTX 3050 Laptop GPU |
| Test samples | 5,386 |
| Input | 4-band, 128 × 128 |
| Output | 4-band, 256 × 256 |
| Scale factor | 2× |
| Band order | B, G, R, NIR |

## Full Test-Set Evaluation

All 5,386 LR images were successfully matched with their corresponding HR reference images and evaluated.

### Normalized-Space Results

| Metric | Result |
|---|---:|
| MAE | 0.093888 |
| RMSE | 0.134765 |
| PSNR | 35.227902 dB |
| SSIM | 0.931044 |

### Original Radiometric-Space Results

| Metric | Result |
|---|---:|
| MAE | 52.545235 |
| RMSE | 78.319965 |
| PSNR | 36.0026 dB |

### Normalized Per-Band Results

| Band | MAE | RMSE | SSIM |
|---|---:|---:|---:|
| B | 0.116893 | 0.161395 | 0.897782 |
| G | 0.085792 | 0.119118 | 0.927715 |
| R | 0.065385 | 0.090108 | 0.952702 |
| NIR | 0.107481 | 0.145552 | 0.945977 |

### Original Radiometric Per-Band MAE

| Band | MAE |
|---|---:|
| B | 34.335392 |
| G | 38.570884 |
| R | 52.810362 |
| NIR | 84.464302 |

### Original Radiometric Per-Band RMSE

| Band | RMSE |
|---|---:|
| B | 47.407244 |
| G | 53.553589 |
| R | 72.779388 |
| NIR | 114.382139 |

## Bicubic Baseline Comparison

The CNN and bicubic baseline were evaluated on the same 5,386 test samples.

Bicubic configuration:

- Interpolation mode: `bicubic`
- `align_corners=False`
- Upscaling factor: 2×
- Same LR inputs and HR reference images
- Same normalized-space metrics

### Overall Comparison

| Metric | CNN | Bicubic |
|---|---:|---:|
| MAE | 0.093888 | 0.107196 |
| RMSE | 0.134765 | 0.155487 |
| PSNR | 35.227902 dB | 33.980997 dB |
| SSIM | 0.931044 | 0.921755 |

### Overall Improvement

- MAE reduction: **12.41%**
- RMSE reduction: **13.33%**
- PSNR improvement: **1.246904 dB**
- SSIM improvement: **0.009289**

The CNN achieved better overall results than bicubic interpolation across all four reported metrics.

## Dataset-Wise Test Distribution

| Dataset | Test Samples |
|---|---:|
| ANJI | 324 |
| ARM | 2,244 |
| BAMBENW2 | 1,293 |
| ES-IC3XG | 1,525 |
| **Total** | **5,386** |

### Dataset-Wise Comparison

| Dataset | CNN MAE | Bicubic MAE | CNN RMSE | Bicubic RMSE |
|---|---:|---:|---:|---:|
| ANJI | 0.135620 | 0.160528 | 0.195302 | 0.236859 |
| ARM | 0.077002 | 0.084636 | 0.115920 | 0.129262 |
| BAMBENW2 | 0.100344 | 0.125405 | 0.136275 | 0.172217 |
| ES-IC3XG | 0.104395 | 0.113623 | 0.148351 | 0.162604 |

The CNN improved all four overall metrics in each of the four datasets.

BAMBENW2 showed the strongest relative reductions in MAE and RMSE. ARM showed the smallest overall SSIM improvement.

## Per-Band Bicubic Comparison

### MAE Reduction

| Band | CNN MAE | Bicubic MAE | Reduction |
|---|---:|---:|---:|
| B | 0.116893 | 0.134710 | 13.226% |
| G | 0.085792 | 0.098526 | 12.924% |
| R | 0.065385 | 0.073132 | 10.594% |
| NIR | 0.107481 | 0.122417 | 12.200% |

### RMSE Reduction

| Band | CNN RMSE | Bicubic RMSE | Reduction |
|---|---:|---:|---:|
| B | 0.161395 | 0.187536 | 13.939% |
| G | 0.119118 | 0.137874 | 13.604% |
| R | 0.090108 | 0.103019 | 12.532% |
| NIR | 0.145552 | 0.166115 | 12.379% |

### SSIM Improvement

| Band | CNN SSIM | Bicubic SSIM | Difference |
|---|---:|---:|---:|
| B | 0.897782 | 0.882788 | +0.014994 |
| G | 0.927715 | 0.917111 | +0.010604 |
| R | 0.952702 | 0.950182 | +0.002520 |
| NIR | 0.945977 | 0.936938 | +0.009039 |

All four bands improved in the overall per-band comparison. Isolated band-specific exceptions occurred in individual dataset-band combinations.

## Visualizations

Representative predictions were generated for all four datasets. Each comparison includes:

- Bicubic-upsampled LR input
- CNN super-resolution prediction
- HR reference target
- RGB composite
- NIR grayscale view

Generated visualizations:

```text
results/model_evaluation/visualizations/
├── ANJI_comparison.png
├── ARM_comparison.png
├── BAMBENW2_comparison.png
└── ES-IC3XG_comparison.png
```

## Evaluation Scripts

```text
src/models/evaluate_super_resolution.py
src/models/compare_bicubic_vs_cnn.py
src/models/compare_full_test_bicubic_vs_cnn.py
src/models/visualize_super_resolution.py
```

## Evaluation Results

```text
results/model_evaluation/test_evaluation.json
results/model_evaluation/bicubic_vs_cnn.json
results/model_evaluation/full_test_bicubic_vs_cnn.json
```

Detailed methodology, numerical results, dataset-wise comparisons, per-band analysis, and interpretation are documented in:

`PHASE_9_FINAL_EVALUATION.md`

## Evaluation Methodology

- MAE and RMSE measure reconstruction error; lower values are better.
- PSNR is reported in decibels; higher values are better.
- SSIM measures structural similarity; higher values generally indicate better structural agreement.
- Overall metrics are arithmetic means of per-image metrics, not pixel-weighted global metrics.
- SSIM was calculated independently per band, averaged across bands, and then across images.
- PSNR uses each HR image's minimum-to-maximum range as its data range.
- Radiometric-space and normalized-space metrics use different scales and should not be directly compared.

## Phase 9 Completion Criteria

- Final Phase 8 checkpoint evaluated: **PASS**
- All 5,386 test samples evaluated: **PASS**
- Normalized-space metrics calculated: **PASS**
- Original radiometric-space metrics calculated: **PASS**
- Per-band evaluation completed: **PASS**
- Bicubic baseline comparison completed on all test samples: **PASS**
- Dataset-wise comparison completed: **PASS**
- Representative visualizations generated: **PASS**
- Numerical results saved and verified: **PASS**
- Detailed evaluation report prepared: **PASS**

**Phase 9 is complete.**

---

# Phase 10 — Final Analysis

**Status:** ⏳ Pending

Planned analysis:

- Analyze model performance across B, G, R, and NIR.
- Analyze spatial reconstruction quality.
- Analyze spectral and radiometric fidelity.
- Examine errors and failure cases.
- Assess suitability for downstream applications.
- Analyze potential impact on NDVI and land-cover classification.
- Interpret dataset-wise and band-wise performance differences.
- Identify limitations of the current model and evaluation methodology.

---

# Phase 11 — Documentation & Finalization

**Status:** ⏳ Pending

Planned work:

- Finalize README.
- Finalize Phase Tracker.
- Document methodology.
- Document final model configuration.
- Document final training and evaluation results.
- Add final visualizations and analysis.
- Clean repository structure.
- Verify reproducibility.
- Review project files and Git history.
- Final Git commit and GitHub push.

---
