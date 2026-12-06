# Multispectral Satellite Image Super-Resolution

## Project Overview

This project develops a deep learning-based **2x super-resolution model for 4-band multispectral Sentinel-2 satellite imagery**.

The model takes 10 m multispectral imagery and generates corresponding 5 m spatial-resolution imagery while aiming to preserve spatial, spectral, and radiometric information.

### Input

- Spatial resolution: **10 m**
- Image size: `128 x 128`
- Number of bands: **4**
- Band order: **B, G, R, NIR**
- Data type: normalized `float32`

### Output

- Spatial resolution: **5 m**
- Image size: `256 x 256`
- Number of bands: **4**
- Band order: **B, G, R, NIR**

### Super-Resolution Factor

**2x spatial super-resolution**

Potential downstream applications include:

- Land-cover classification
- NDVI analysis
- Multispectral image analysis

---

# Project Dataset

The project uses four multispectral satellite datasets:

- ANJI
- ARM
- BAMBENW2
- ES-IC3XG

## Dataset Summary

| Dataset | TIFF Files | Valid LR/HR Pairs |
|---|---:|---:|
| ANJI | 4,624 | 2,312 |
| ARM | 31,718 | 15,859 |
| BAMBENW2 | 11,538 | 9,018 |
| ES-IC3XG | 17,644 | 8,822 |
| **Total** | **65,524** | **36,011** |

All **36,011 indexed LR/HR pairs** were verified to have corresponding files.

---

# Data Processing Pipeline

```text
Raw Satellite Data
        |
        v
Data Extraction
        |
        v
Pair Verification
        |
        v
Data Quality Audit
        |
        v
5 m to 10 m Resampling
        |
        v
Spatial Train/Validation/Test Split
        |
        v
Training-Only Normalization
        |
        v
Model-Ready Dataset
        |
        v
Model Development
        |
        v
Final Model Training
        |
        v
Full Test-Set Evaluation
        |
        v
Bicubic Baseline Comparison
        |
        v
Final Analysis
```

---

# Phase 1 - Project Setup

**Status: Completed**

- Project repository initialized.
- Project directory structure established.
- Python virtual environment configured.
- Required dependencies installed.
- Git and GitHub repository configured.
- Initial project documentation created.

---

# Phase 2 - Data Extraction

**Status: Completed**

Four datasets were extracted and organized:

- ANJI
- ARM
- BAMBENW2
- ES-IC3XG

A total of **65,524 TIFF files** were identified across the four datasets.

---

# Phase 3 - Data Verification

**Status: Completed**

A total of **36,011 LR/HR pairs** were verified.

### Verification Results

- Expected pairs: **36,011**
- Missing LR files: **0**
- Missing HR files: **0**
- Duplicate LR files: **0**
- Duplicate HR files: **0**
- Duplicate LR/HR pairs: **0**

Representative structural validation confirmed:

```text
10 m: 128 x 128
        |
        | 2x spatial relationship
        v
5 m: 256 x 256
```

Each verified pair contains four multispectral bands.

Structural validation was performed on representative pairs and random samples from all four datasets. Full structural opening of all 36,011 TIFF pairs was not performed because of the substantial processing time.

---

# Phase 4 - Data Quality Audit

**Status: Completed**

A complete pixel-level audit was performed across all **36,011 images**.

The audit checked:

- Negative values
- Zero values
- NaN values
- Positive infinity
- Negative infinity
- Minimum and maximum values
- Mean and standard deviation

## Global Pixel Statistics

| Band | Total Pixels | Negative | Zero | NaN | +Inf | -Inf |
|---|---:|---:|---:|---:|---:|---:|
| B | 144,539,648 | 39,067 | 29,663 | 0 | 0 | 0 |
| G | 144,539,648 | 9,190 | 7,001 | 0 | 0 | 0 |
| R | 144,539,648 | 40,500 | 52,042 | 0 | 0 | 0 |
| NIR | 144,539,648 | 9,566 | 89,198 | 0 | 0 | 0 |

## Global Statistics

| Band | Minimum | Maximum | Mean | Std |
|---|---:|---:|---:|---:|
| B | -285 | 15,654 | 330.95 | 196.31 |
| G | -257 | 14,668 | 508.41 | 230.70 |
| R | -302 | 14,650 | 527.91 | 318.17 |
| NIR | -215 | 13,350 | 2,239.60 | 766.19 |

## Quality Findings

- NaN pixels: **0**
- Positive infinity pixels: **0**
- Negative infinity pixels: **0**
- TIFF-level NoData value was not present.
- Negative and zero pixel values were observed.
- Negative and zero values were preserved rather than automatically removed because they could not safely be classified as NoData or corruption.
- IQR-based statistical screening was performed.
- IQR results were treated as statistical screening rather than proof of invalid data.

### Phase 4 Outputs

```text
results/phase4/per_dataset_pixel_statistics.csv
results/phase4/per_image_pixel_statistics.csv
results/phase4/iqr_outlier_summary.csv
```

---

# Phase 5 - Data Preprocessing

**Status: Completed**

The original 5 m imagery was resampled to the 10 m spatial grid using bilinear resampling.

## Resampling Configuration

```text
5 m reference
256 x 256
      |
      | Bilinear resampling
      v
10 m grid
128 x 128
```

- Source: 5 m imagery
- Target: 10 m grid
- Input dimensions: `256 x 256`
- Output dimensions: `128 x 128`
- Bands: 4
- Data type: `float32`
- CRS preserved
- Original values were not overwritten

## Resampling Results

| Dataset | Successful | Failed |
|---|---:|---:|
| ANJI | 2,312 | 0 |
| ARM | 15,859 | 0 |
| BAMBENW2 | 9,018 | 0 |
| ES-IC3XG | 8,822 | 0 |
| **Total** | **36,011** | **0** |

The resampled data was stored separately under:

```text
data/processed/resampled_05m_to_10m_final
```

The original extracted imagery was preserved.

## Validation

All 36,011 generated files were validated for:

- 4 bands
- `128 x 128` dimensions
- `float32` data type
- Valid CRS
- 10 m resolution
- Finite pixel values

Pixel validation:

- Total pixels: **2,360,016,896**
- NaN: **0**
- +Inf: **0**
- -Inf: **0**

Negative values were preserved intentionally.

---

# Phase 6 - Dataset Preparation

**Status: Completed**

The final model-ready dataset was created using all four source datasets.

## Spatial Dataset Split

The dataset was divided into training, validation, and test sets using spatial grouping and random seed `42`.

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

**Spatial leakage check: PASS**

No spatial group was shared between the train, validation, and test sets.

## Dataset-Wise Split

| Dataset | Train | Validation | Test |
|---|---:|---:|---:|
| ANJI | 1,591 | 397 | 324 |
| ARM | 11,221 | 2,394 | 2,244 |
| BAMBENW2 | 6,455 | 1,270 | 1,293 |
| ES-IC3XG | 6,007 | 1,290 | 1,525 |
| **Total** | **25,274** | **5,351** | **5,386** |

## Training Normalization

Normalization statistics were calculated using the **training split only**.

Shared statistics were calculated from the training LR and HR imagery.

### Band Order

```text
B, G, R, NIR
```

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

## Model-Ready Dataset

The final model-ready dataset contains:

- 4-channel LR input
- 4-channel HR target
- Normalized `float32` imagery
- Separate train/validation/test splits
- Training-derived normalization statistics

### Final Validation

| Split | Expected | LR | HR |
|---|---:|---:|---:|
| Train | 25,274 | 25,274 | 25,274 |
| Validation | 5,351 | 5,351 | 5,351 |
| Test | 5,386 | 5,386 | 5,386 |
| **Total** | **36,011** | **36,011** | **36,011** |

**Model-ready dataset validation: PASS**

- Expected pairs: **36,011**
- Validated pairs: **36,011**
- Failed pairs: **0**

---

# Phase 7 - Model Development

**Status: Completed**

Phase 7 focused on designing, implementing, validating, and evaluating the 4-band multispectral super-resolution CNN using the final Phase 6 model-ready dataset.

## Model Architecture

A 4-band convolutional neural network was implemented for 2x multispectral super-resolution.

The architecture uses:

- Residual blocks
- PixelShuffle-based upsampling
- L1 loss
- Four input channels
- Four output channels

### Model Configuration

| Parameter | Value |
|---|---|
| Framework | PyTorch |
| Device | CPU |
| Input channels | 4 |
| Output channels | 4 |
| Input size | `128 x 128` |
| Output size | `256 x 256` |
| Scale factor | 2x |
| Batch size | 4 |
| Learning rate | `1e-4` |
| Loss | L1 |
| Parameters | 484,740 |

## Development Training Run

A **3-epoch development run** was completed using the full Phase 6 training and validation datasets.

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

### Development Checkpoint

```text
results/model_training/models/best_model.pth
```

### Development Training History

```text
results/model_training/training_history.json
```

## Development Test Evaluation

The development checkpoint was evaluated on the complete held-out test set containing **5,386 samples**.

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

A representative development prediction was generated from the held-out test set:

```text
results/model_evaluation/prediction_4band.tif
```

The prediction GeoTIFF was independently validated.

| Check | Result |
|---|---|
| Number of bands | 4 |
| Dimensions | `256 x 256` |
| Data type | `float32` |
| CRS | `EPSG:32650` |
| Spatial resolution | `5 m x 5 m` |
| All prediction values finite | PASS |

Prediction value range:

```text
Minimum: -3.0747695
Maximum:  3.6279116
```

**Phase 7 is complete.** The 3-epoch run is retained as the historical development run. The final training run is documented separately in Phase 8.

---

# Phase 8 - Final Model Training

**Status: Completed**

Phase 8 completed the final 10-epoch training run of the 4-band multispectral super-resolution CNN using the Phase 6 model-ready training and validation splits.

## Final Training Configuration

| Parameter | Value |
|---|---|
| Framework | PyTorch |
| Device | NVIDIA GeForce RTX 3050 Laptop GPU |
| Acceleration | CUDA |
| Model | Phase 7 4-band CNN |
| Model parameters | 484,740 |
| Training samples | 25,274 |
| Validation samples | 5,351 |
| Test samples | 5,386 (held out for Phase 9) |
| Batch size | 4 |
| Epochs | 10 |
| Optimizer | Adam |
| Learning rate | `1e-4` |
| Loss function | L1 |
| Random seed | `42` |
| CPU threads | 4 |
| DataLoader workers | 0 |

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

Training and validation losses decreased over the run.

## Final Model Artifacts

Best model checkpoint:

```text
results/model_training/final/models/best_model.pth
```

Training history:

```text
results/model_training/final/training_history.json
```

The recovery checkpoint `latest_checkpoint.pth` was retained locally and was not included in the published Phase 8 results.

**Phase 8 is complete.**

---

# Phase 9 - Final Model Evaluation

**Status: Completed**

Phase 9 evaluated the final Phase 8 checkpoint on the complete held-out test set and compared the CNN against a bicubic interpolation baseline.

## Evaluation Configuration

| Parameter | Value |
|---|---|
| Checkpoint | `results/model_training/final/models/best_model.pth` |
| Best checkpoint epoch | 10 |
| Device | NVIDIA GeForce RTX 3050 Laptop GPU |
| Test samples | 5,386 |
| Input | 4-band, `128 x 128` |
| Output | 4-band, `256 x 256` |
| Scale factor | 2x |
| Band order | B, G, R, NIR |

All 5,386 test LR images were successfully matched with their corresponding HR reference images.

## Full Test-Set Evaluation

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

The CNN and bicubic baseline were evaluated on the same 5,386 test samples, using the same LR inputs, HR reference images, and normalized-space metrics.

### Bicubic Configuration

- Interpolation mode: `bicubic`
- `align_corners=False`
- Upscaling factor: 2x
- Target dimensions: `256 x 256`

### Overall Comparison

| Metric | CNN | Bicubic |
|---|---:|---:|
| MAE | 0.093888 | 0.107196 |
| RMSE | 0.134765 | 0.155487 |
| PSNR | 35.227902 dB | 33.980997 dB |
| SSIM | 0.931044 | 0.921755 |

### Overall Improvement

| Metric | CNN Improvement |
|---|---:|
| MAE reduction | 12.41% |
| RMSE reduction | 13.33% |
| PSNR improvement | 1.246904 dB |
| SSIM improvement | 0.009289 |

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

## Visual Results

Representative comparisons were generated for all four datasets.

Each visualization includes:

- Bicubic-upsampled LR input
- CNN super-resolution prediction
- HR reference target
- RGB composite
- NIR grayscale view

### Generated Visualizations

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

## Phase 9 Completion

- Final Phase 8 checkpoint evaluated: **PASS**
- All 5,386 test samples evaluated: **PASS**
- Normalized-space metrics calculated: **PASS**
- Original radiometric-space metrics calculated: **PASS**
- Per-band evaluation completed: **PASS**
- Full-test bicubic comparison completed: **PASS**
- Dataset-wise comparison completed: **PASS**
- Representative visualizations generated: **PASS**
- Numerical results saved and verified: **PASS**
- Detailed evaluation report prepared: **PASS**

**Phase 9 is complete.**

---

# Phase 10 - Final Analysis

**Status: Pending**

Planned work:

- Analyze model performance across B, G, R, and NIR.
- Analyze spatial reconstruction quality.
- Analyze spectral and radiometric fidelity.
- Examine errors and failure cases.
- Assess suitability for downstream applications.
- Analyze potential impact on NDVI and land-cover classification.
- Interpret dataset-wise and band-wise performance differences.
- Identify limitations of the current model and evaluation methodology.

---

# Phase 11 - Documentation and Finalization

**Status: In Progress**

The README, Phase Tracker, and Phase 9 evaluation report have been updated locally.

Remaining work:

- Complete Phase 10 final analysis.
- Finalize project documentation.
- Add final analysis and visualizations.
- Review repository structure.
- Verify reproducibility.
- Verify Git-tracked deliverables.
- Complete final Git commit and GitHub push.

---

# Repository Structure

The following shows the main project areas and important Phase 8 and Phase 9 files. Large raw and prepared datasets are maintained separately from the source-code documentation.

```text
capstone-project/
|
|-- data/
|   |-- prepared/
|   |   |-- train/
|   |   |-- validation/
|   |   |-- test/
|   |   `-- normalization/
|   |
|   `-- processed/
|
|-- src/
|   |-- preprocessing/
|   |   |-- create_model_ready_dataset.py
|   |   `-- validate_model_ready_dataset.py
|   |
|   `-- models/
|       |-- train_super_resolution.py
|       |-- evaluate_super_resolution.py
|       |-- compare_bicubic_vs_cnn.py
|       |-- compare_full_test_bicubic_vs_cnn.py
|       `-- visualize_super_resolution.py
|
|-- results/
|   |-- model_training/
|   |   `-- final/
|   |       |-- models/
|   |       |   `-- best_model.pth
|   |       `-- training_history.json
|   |
|   `-- model_evaluation/
|       |-- test_evaluation.json
|       |-- bicubic_vs_cnn.json
|       |-- full_test_bicubic_vs_cnn.json
|       `-- visualizations/
|           |-- ANJI_comparison.png
|           |-- ARM_comparison.png
|           |-- BAMBENW2_comparison.png
|           `-- ES-IC3XG_comparison.png
|
|-- PHASE_TRACKER.md
|-- PHASE_9_FINAL_EVALUATION.md
|-- README.md
`-- requirements.txt
```

---

# Current Project Status

| Area | Status |
|---|---|
| Project setup | Complete |
| Data extraction | Complete |
| Pair verification | Complete |
| Data quality audit | Complete |
| Data preprocessing | Complete |
| Dataset preparation | Complete |
| Model development | Complete |
| Final model training | Complete |
| Full test-set evaluation | Complete |
| Bicubic baseline comparison | Complete |
| Representative visualizations | Complete |
| Final analysis | Pending |
| Final documentation and publication | In progress |

## Key Final Results

<details>
<summary>Final CNN performance on the 5,386-sample test set</summary>

| Metric | CNN |
|---|---:|
| MAE | 0.093888 |
| RMSE | 0.134765 |
| PSNR | 35.227902 dB |
| SSIM | 0.931044 |

**Improvement over bicubic:**

- MAE reduction: **12.41%**
- RMSE reduction: **13.33%**
- PSNR improvement: **1.246904 dB**
- SSIM improvement: **0.009289**

</details>

## Current Focus

**Phase 9 - Model Evaluation is complete.**

The next stage is **Phase 10 - Final Analysis**, followed by final documentation review and publication.

The final CNN demonstrates improved overall reconstruction metrics compared with bicubic interpolation on the complete held-out test set. Further analysis will examine its limitations, band-wise behavior, and potential downstream applicability.
