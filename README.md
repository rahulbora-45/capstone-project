# Multispectral Satellite Image Super-Resolution

## Project Overview

This project focuses on developing a deep learning-based **2× super-resolution model for 4-band multispectral Sentinel-2 satellite imagery**.

The final model is designed to take **4-band Sentinel-2 imagery at 10 m spatial resolution** and generate corresponding **5 m spatial-resolution imagery** while preserving spatial, spectral, and radiometric information.

### Input

- Spatial resolution: **10 m**
- Image size: **128 × 128**
- Number of bands: **4**
- Band order: **B, G, R, NIR**
- Data type: normalized `float32`

### Output

- Spatial resolution: **5 m**
- Image size: **256 × 256**
- Number of bands: **4**
- Band order: **B, G, R, NIR**

### Super-Resolution Factor

**2× spatial super-resolution**

The project aims to improve spatial resolution while maintaining spectral and radiometric fidelity for potential downstream applications such as:

- Land-cover classification
- NDVI analysis
- Multispectral image analysis

---

# Project Dataset

The project uses four extracted multispectral satellite datasets:

- ANJI
- ARM
- BAMBENW2
- ES-IC3XG

### Dataset Summary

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

The project follows the pipeline:

```text
Raw Satellite Data
        ↓
Data Extraction
        ↓
Pair Verification
        ↓
Data Quality Audit
        ↓
5 m → 10 m Resampling
        ↓
Spatial Train/Validation/Test Split
        ↓
Training-Only Normalization
        ↓
Model-Ready Dataset
        ↓
Model Development
        ↓
Final Model Training
        ↓
Model Evaluation
        ↓
Final Analysis
```

---

# Phase 1 — Project Setup

**Status: ✅ Completed**

Project structure, Python environment, dependencies, Git configuration, and initial documentation were established.

---

# Phase 2 — Data Extraction

**Status: ✅ Completed**

Four datasets were extracted and organized:

- ANJI
- ARM
- BAMBENW2
- ES-IC3XG

A total of **65,524 TIFF files** were identified across the four datasets.

---

# Phase 3 — Data Verification

**Status: ✅ Completed**

A total of **36,011 LR/HR pairs** were verified.

### Verification Results

- Missing LR files: **0**
- Missing HR files: **0**
- Duplicate LR files: **0**
- Duplicate HR files: **0**
- Duplicate LR/HR pairs: **0**

Representative structural validation confirmed:

```text
10 m: 128 × 128
        ↓ 2×
5 m: 256 × 256
```

Each verified pair contains four multispectral bands.

Structural validation was performed on representative pairs and random samples from all four datasets. Full structural opening of all 36,011 TIFF pairs was not performed because of the substantial processing time.

---

# Phase 4 — Data Quality Audit

**Status: ✅ Completed**

A complete pixel-level audit was performed across all **36,011 images**.

The audit checked:

- Negative values
- Zero values
- NaN values
- Positive infinity
- Negative infinity
- Minimum and maximum values
- Mean and standard deviation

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

# Phase 5 — Data Preprocessing

**Status: ✅ Completed**

The original 5 m imagery was resampled to the 10 m spatial grid using bilinear resampling.

### Resampling

```text
5 m reference
256 × 256
      ↓
Bilinear resampling
      ↓
10 m grid
128 × 128
```

### Resampling Results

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

### Validation

All 36,011 generated files were validated for:

- 4 bands
- `128 × 128` dimensions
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

# Phase 6 — Dataset Preparation

**Status: ✅ Completed**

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

---

## Dataset-wise Split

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

---

## Model-Ready Dataset

The final model-ready dataset contains:

- 4-channel LR input
- 4-channel HR target
- normalized `float32` imagery
- separate train/validation/test splits
- training-derived normalization statistics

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

# Phase 7 — Model Development

**Status: ✅ Completed**

Phase 7 focused on designing, implementing, validating, and evaluating the 4-band multispectral super-resolution CNN using the final Phase 6 model-ready dataset.

## Model

A 4-band convolutional neural network was implemented for 2× multispectral super-resolution.

### Model Configuration

| Parameter | Value |
|---|---|
| Framework | PyTorch |
| Device | CPU |
| Input channels | 4 |
| Output channels | 4 |
| Input size | `128 × 128` |
| Output size | `256 × 256` |
| Scale factor | 2× |
| Batch size | 4 |
| Learning rate | `1e-4` |
| Loss | L1 |
| Parameters | 484,740 |

The model accepts:

```text
(B, G, R, NIR)
```

and produces:

```text
(B, G, R, NIR)
```

at 2× spatial resolution.

---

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

### Model Checkpoint

```text
results/model_training/models/best_model.pth
```

### Training History

```text
results/model_training/training_history.json
```

---

## Test Evaluation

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

---

## Prediction Artifact

A representative prediction was generated from the held-out test set and saved as:

```text
results/model_evaluation/prediction_4band.tif
```

The prediction GeoTIFF was independently validated.

### Prediction Validation

| Check | Result |
|---|---|
| File exists | PASS |
| Number of bands | 4 |
| Spatial dimensions | `256 × 256` |
| Data type | `float32` |
| CRS | `EPSG:32650` |
| Spatial resolution | `5 m × 5 m` |
| All values finite | PASS |

Prediction value range:

```text
Minimum: -3.0747695
Maximum:  3.6279116
```

The complete test evaluation results were saved to:

```text
results/model_evaluation/test_evaluation.json
```

---

## Phase 7 Completion

The following requirements were completed:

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

> **Note:** The 3-epoch run is a development/model-validation run. Phase 8 will perform the final model training using the finalized configuration.

---

# Phase 8 — Model Training

**Status: ⏳ Pending**

Phase 8 will perform the final model training using the finalized model-development configuration.

Planned work:

- Define the final training configuration.
- Train the finalized model using the Phase 6 training split.
- Monitor training and validation loss.
- Save the final/best model checkpoint.
- Record training history.
- Verify the final training configuration and outputs.

---

# Phase 9 — Model Evaluation

**Status: ⏳ Pending**

The final Phase 8 trained model will be evaluated on the held-out **5,386-sample test set**.

Planned evaluation includes:

- MAE
- RMSE
- PSNR
- SSIM
- Normalized-space evaluation
- Original-radiometric-space evaluation
- Per-band performance
- Representative prediction inspection
- Comparison with HR reference imagery

---

# Phase 10 — Final Analysis

**Status: ⏳ Pending**

Final analysis will examine:

- Spatial reconstruction quality
- Spectral fidelity
- Radiometric fidelity
- Band-wise errors
- Failure cases
- Prediction examples
- Potential usefulness for NDVI analysis
- Potential usefulness for land-cover classification

---

# Phase 11 — Documentation & Finalization

**Status: ⏳ Pending**

Finalization will include:

- Complete README documentation
- Final Phase Tracker update
- Final model and training documentation
- Final evaluation results
- Visualizations
- Final analysis
- Repository cleanup
- Reproducibility verification
- Final Git commit and GitHub push

---

# Repository Structure

```text
Capstone-Project/
│
├── data/
│   ├── extracted/
│   ├── processed/
│   └── prepared/
│       ├── splits/
│       ├── normalization/
│       └── dataset/
│
├── results/
│   ├── phase4/
│   ├── model_training/
│   └── model_evaluation/
│
├── scripts/
│
├── src/
│   ├── preprocessing/
│   └── models/
│
├── PHASE_TRACKER.md
├── README.md
└── requirements.txt
```

---

# Current Project Status

| Area | Status |
|---|---|
| Data extraction | ✅ Complete |
| Pair verification | ✅ Complete |
| Data quality audit | ✅ Complete |
| Data preprocessing | ✅ Complete |
| Dataset preparation | ✅ Complete |
| Model development | ✅ Complete |
| Final model training | ⏳ Pending |
| Final model evaluation | ⏳ Pending |
| Final analysis | ⏳ Pending |
| Final documentation | ⏳ Pending |

## Current Focus

**Phase 7 — Model Development is complete.**

The next project stage is **Phase 8 — Final Model Training**.

The Phase 7 development run successfully verified the 4-band 2× super-resolution architecture, training pipeline, checkpointing, test evaluation, per-band metrics, and prediction generation using the final Phase 6 model-ready dataset.