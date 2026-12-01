# Project Phase Tracker

## Project: Multispectral Satellite Image Super-Resolution

This document tracks the implementation progress of the multispectral satellite image super-resolution project.

The final objective is to develop a **4-band 2× super-resolution model** that takes 10 m Sentinel-2 imagery of size **128 × 128** and generates corresponding 5 m imagery of size **256 × 256**, while preserving spatial, spectral, and radiometric information.

---

# Phase 1 — Project Setup

**Status:** Completed

### Completed Work

- Created the project repository.
- Established the project directory structure.
- Configured the Python development environment.
- Configured Git and GitHub.
- Defined the project objective and overall pipeline.
- Established the 4-band multispectral super-resolution task:
  - B
  - G
  - R
  - NIR
- Defined the 2× super-resolution relationship:
  - Input: 10 m, 128 × 128
  - Target: 5 m, 256 × 256

### Result

The project environment and initial project structure were successfully established.

---

# Phase 2 — Data Extraction

**Status:** Completed

### Completed Work

Extracted and inspected the four source datasets:

- ANJI
- ARM
- BAMBENW2
- ES-IC3XG

### Dataset Summary

| Dataset | TIFF Images | Index Records |
|---|---:|---:|
| ANJI | 4,624 | 2,312 |
| ARM | 31,718 | 15,859 |
| BAMBENW2 | 11,538 | 9,018 |
| ES-IC3XG | 17,644 | 8,822 |
| **Total** | **65,524** | **36,011** |

### Validation

All extracted TIFF files were checked for readability.

```text
Total TIFF files : 65,524
Readable TIFFs   : 65,524
Unreadable TIFFs : 0
```

### Result

The complete source dataset was successfully extracted and preserved.

---

# Phase 3 — Data Verification

**Status:** Completed

### Completed Work

Verified the indexed 10 m / 5 m image pairs across all four datasets.

### Pair Existence Validation

| Dataset | Indexed Pairs | Valid Pairs | Missing |
|---|---:|---:|---:|
| ANJI | 2,312 | 2,312 | 0 |
| ARM | 15,859 | 15,859 | 0 |
| BAMBENW2 | 9,018 | 9,018 | 0 |
| ES-IC3XG | 8,822 | 8,822 | 0 |
| **Total** | **36,011** | **36,011** | **0** |

### Duplicate Validation

Checked for duplicate:

- 10 m image paths
- 5 m image paths
- Complete 10 m / 5 m pairs

No duplicates were found.

### Structural Verification

Representative image pairs from all four datasets were inspected.

The checks confirmed:

- 4 spectral bands
- 10 m images: 128 × 128
- 5 m images: 256 × 256
- 2× spatial relationship
- Matching CRS
- Matching spatial bounds
- Correct spatial resolutions
- Readable TIFF files

Random samples from each dataset also confirmed the expected:

```text
10 m → 128 × 128
5 m  → 256 × 256
```

### Verification Note

File existence was verified for all 36,011 indexed pairs.

Because opening every TIFF pair structurally with Rasterio is computationally expensive, full structural inspection was not performed for every pair. Representative and random structural validation was used instead.

### Result

The complete indexed dataset was verified for file availability and pair consistency.

---

# Phase 4 — Data Quality Audit

**Status:** Completed

### Completed Work

Performed a full pixel-level quality audit across all **36,011 indexed image-pair records**.

The audit examined:

- Negative pixel values
- Zero-valued pixels
- NaN values
- Positive infinity
- Negative infinity
- Minimum values
- Maximum values
- Mean values
- Standard deviation
- Per-image statistics
- Per-dataset statistics
- Date/scene-level distributions
- IQR-based statistical outlier screening

---

## Global Pixel Audit

| Band | Total Pixels | Negative | Zero | NaN | +Inf | -Inf |
|---|---:|---:|---:|---:|---:|---:|
| B | 144,539,648 | 39,067 | 29,663 | 0 | 0 | 0 |
| G | 144,539,648 | 9,190 | 7,001 | 0 | 0 | 0 |
| R | 144,539,648 | 40,500 | 52,042 | 0 | 0 | 0 |
| NIR | 144,539,648 | 9,566 | 89,198 | 0 | 0 | 0 |

### Global Radiometric Statistics

| Band | Min | Max | Mean | Std |
|---|---:|---:|---:|---:|
| B | -285 | 15,654 | 330.95 | 196.31 |
| G | -257 | 14,668 | 508.41 | 230.70 |
| R | -302 | 14,650 | 527.91 | 318.17 |
| NIR | -215 | 13,350 | 2,239.60 | 766.19 |

### Findings

- NaN values: 0
- Positive infinity values: 0
- Negative infinity values: 0
- Negative values were found in all four bands.
- Zero values were found in all four bands.
- Negative and zero values vary by dataset and acquisition date.
- No TIFF-level NoData value was defined.
- Negative and zero values were therefore not automatically classified as invalid NoData.

---

## TIFF Metadata Audit

Representative TIFF files from all four datasets were inspected.

The audit confirmed:

- GeoTIFF format
- 4 bands
- 128 × 128 dimensions
- 10 m spatial resolution
- `int16` source pixel datatype
- No TIFF-level NoData value
- Valid dataset-specific projected CRS

### Data Handling Decision

Because no TIFF-level NoData value was defined, negative and zero values were preserved rather than being automatically removed, replaced, or clipped.

---

## Statistical Outlier Screening

An IQR-based screening procedure was applied to per-image band mean values.

```text
IQR = Q3 - Q1

Lower Bound = Q1 - 1.5 × IQR

Upper Bound = Q3 + 1.5 × IQR
```

Images outside these statistical bounds were flagged for investigation.

The IQR results were treated as **statistical screening only**, not proof of corrupted imagery.

No source imagery was deleted or modified because of the IQR results.

---

## Phase 4 Output Files

Generated:

```text
results/
└── phase4/
    ├── per_dataset_pixel_statistics.csv
    ├── per_image_pixel_statistics.csv
    └── iqr_outlier_summary.csv
```

### Result

Phase 4 was completed successfully with the full multi-dataset quality audit.

Original source imagery remains unchanged.

---

# Phase 5 — Data Preprocessing

**Status:** Completed

### Completed Work

Processed the complete set of **36,011 indexed 10 m / 5 m image pairs** across all four datasets.

### Dataset Coverage

| Dataset | Pairs Processed | Failed |
|---|---:|---:|
| ANJI | 2,312 | 0 |
| ARM | 15,859 | 0 |
| BAMBENW2 | 9,018 | 0 |
| ES-IC3XG | 8,822 | 0 |
| **Total** | **36,011** | **0** |

### Preprocessing Operations

- Read verified 10 m / 5 m image pairs.
- Resampled the 5 m reference imagery to the corresponding 10 m grid.
- Used bilinear resampling.
- Preserved the four spectral bands:
  - B
  - G
  - R
  - NIR
- Converted processed outputs to `float32`.
- Verified CRS consistency.
- Verified matching spatial bounds.
- Used the corresponding 10 m dimensions for the processed output.
- Preserved negative and zero pixel values.
- Did not apply arbitrary clipping or replacement.
- Preserved original source imagery.

### Output Directory

```text
data/
└── processed/
    └── resampled_05m_to_10m_final/
```

---

## Phase 5 TIFF Validation

All **36,011 processed TIFF files** were independently validated.

Validation confirmed:

- 4 bands
- 128 × 128 dimensions
- `float32` datatype
- CRS present
- 10 m spatial resolution
- Valid TIFF structure

```text
Total TIFFs : 36,011
Invalid     : 0
STATUS      : PASS
```

---

## Phase 5 Pixel Validation

A total of **2,360,016,896 pixels** were validated.

| Metric | Result |
|---|---:|
| Total pixels | 2,360,016,896 |
| NaN pixels | 0 |
| +Inf pixels | 0 |
| -Inf pixels | 0 |
| Finite pixels | 2,360,016,896 |
| Global minimum | -1024.0 |
| Global maximum | 12,323.0 |
| Global mean | 1,338.0312 |
| Global standard deviation | 1,014.7992 |

```text
STATUS : PASS
```

### Data Preservation

Negative values were retained because Phase 4 identified negative values in the original imagery but did not establish them as invalid NoData values.

Therefore, the preprocessing pipeline does not arbitrarily remove or clip negative values.

### Result

Phase 5 successfully produced and validated:

- 36,011 processed TIFFs
- 4 bands per TIFF
- 128 × 128 dimensions
- `float32` pixel values
- 10 m spatial resolution
- All four source datasets
- 0 NaN values
- 0 infinite values

Original source imagery remains unchanged.

---

# Phase 6 — Dataset Preparation

**Status:** Pending

### Objective

Prepare the final machine-learning-ready dataset from the validated Phase 5 outputs.

### Planned Work

1. Create the final train/validation/test split across all four datasets.
2. Apply spatial grouping to prevent data leakage.
3. Ensure no image pair appears in multiple splits.
4. Ensure spatially related groups do not cross train, validation, and test sets.
5. Generate the final LR/HR dataset structure required by the model.
6. Calculate normalization statistics using the training split only.
7. Apply training-derived normalization parameters to validation and test data.
8. Validate the prepared dataset.
9. Verify the final number of training, validation, and test samples.
10. Document the split and normalization process.

### Data Leakage Checks

Data leakage will be explicitly checked during Phase 6.

The validation will ensure:

- No duplicate image pair crosses splits.
- No spatial group crosses splits.
- Validation data is not used for training statistics.
- Test data is not used for training statistics.
- Normalization statistics are calculated from training data only.
- The same normalization parameters are used consistently for validation and test data.

### Result Expected

A validated machine-learning-ready dataset containing:

```text
Train
├── LR
└── HR

Validation
├── LR
└── HR

Test
├── LR
└── HR
```

---

# Phase 7 — Model Development

**Status:** Pending

### Objective

Develop the final **4-band 2× multispectral super-resolution CNN** using the prepared dataset.

### Planned Work

- Define the final 4-channel model architecture.
- Input tensor:
  - 4 channels
  - 128 × 128
- Output tensor:
  - 4 channels
  - 256 × 256
- Implement the super-resolution network.
- Define the training loss.
- Implement the training pipeline.
- Implement checkpoint saving.
- Implement validation during training.
- Ensure the model uses the final Phase 6 prepared dataset.

### Model Requirements

The final model must:

- Accept B, G, R, NIR input.
- Perform 2× spatial upsampling.
- Produce B, G, R, NIR output.
- Preserve spectral information.
- Preserve radiometric information.
- Be compatible with the project's CPU-based development environment.

---

# Phase 8 — Model Training

**Status:** Pending

### Planned Work

- Train the final model using the Phase 6 training dataset.
- Monitor training loss.
- Monitor validation loss.
- Save the best-performing checkpoint.
- Record training history.
- Compare training and validation behavior.
- Ensure test data is not used during training.

### Training Outputs

Expected outputs include:

```text
results/
└── model_training/
    ├── models/
    │   └── best_model.pth
    └── training_history.json
```

---

# Phase 9 — Model Evaluation

**Status:** Pending

### Objective

Evaluate the trained super-resolution model on the held-out test dataset.

### Planned Evaluation

Compare:

```text
LR Input
   │
   ▼
Super-Resolution Model
   │
   ▼
Predicted HR
   │
   └──────────────┐
                  ▼
              Reference HR
```

### Evaluation Metrics

The model will be evaluated using metrics such as:

- MAE
- RMSE
- PSNR
- SSIM

Metrics will be calculated:

- Overall
- Per spectral band
- Across the test dataset

### Spectral and Radiometric Evaluation

Additional analysis will examine:

- Band-wise errors
- Spectral consistency
- Radiometric differences
- Prediction range
- Preservation of spatial details
- Preservation of spectral relationships

### Visual Evaluation

Representative test samples will be compared using:

- LR input
- Predicted HR
- Reference HR

### Hallucination Analysis

Potential hallucinated or unsupported high-frequency details will be investigated during Phase 9.

The analysis will compare predicted details against the reference HR imagery rather than assuming that visually sharp output is automatically correct.

Potential indicators include:

- Incorrect spatial structures
- Artificial edges
- Spectral inconsistencies
- Radiometric deviations
- Details present in prediction but unsupported by reference imagery

---

# Phase 10 — Final Analysis

**Status:** Pending

### Planned Work

Analyze the final model results and determine:

- Overall reconstruction quality
- Band-specific performance
- Spectral fidelity
- Radiometric fidelity
- Spatial reconstruction quality
- Generalization across datasets
- Strengths and limitations of the model

### Potential Downstream Analysis

Where appropriate, the final analysis may examine whether the super-resolved imagery maintains useful information for:

- Land-cover classification
- NDVI analysis
- Multispectral image interpretation

---

# Phase 11 — Documentation & Finalization

**Status:** Pending

### Planned Work

- Finalize README documentation.
- Finalize `PHASE_TRACKER.md`.
- Document model architecture.
- Document training configuration.
- Document evaluation results.
- Document limitations.
- Document final conclusions.
- Clean unnecessary temporary files.
- Verify repository structure.
- Verify Git status.
- Commit final project changes.
- Push the final project to GitHub.

---

# Overall Project Status

| Phase | Status |
|---|---|
| Phase 1 — Project Setup | ✅ Completed |
| Phase 2 — Data Extraction | ✅ Completed |
| Phase 3 — Data Verification | ✅ Completed |
| Phase 4 — Data Quality Audit | ✅ Completed |
| Phase 5 — Data Preprocessing | ✅ Completed |
| Phase 6 — Dataset Preparation | ⏳ Pending |
| Phase 7 — Model Development | ⏳ Pending |
| Phase 8 — Model Training | ⏳ Pending |
| Phase 9 — Model Evaluation | ⏳ Pending |
| Phase 10 — Final Analysis | ⏳ Pending |
| Phase 11 — Documentation & Finalization | ⏳ Pending |

---

# Data Preservation Principle

The project follows the principle of preserving original data.

The following rules are maintained:

- Original extracted imagery is never overwritten.
- Original TIFF files are not modified.
- Generated preprocessing outputs are stored separately.
- Audit outputs are stored separately.
- Statistical screening does not automatically delete data.
- Any model-ready transformations are generated into separate directories.
- Final datasets are derived from validated source data.

---

# Current Next Step

**Phase 6 — Dataset Preparation**

The immediate next task is to prepare the final train/validation/test dataset from the validated Phase 5 outputs.

Phase 6 will focus particularly on:

- Spatially safe dataset splitting
- Data leakage prevention
- LR/HR dataset generation
- Training-only normalization statistics
- Prepared dataset validation

Only after Phase 6 is validated will the project proceed to the final model development and training stages.