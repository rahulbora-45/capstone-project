# Capstone Project Phase Tracker

## Project Title
**Multispectral Satellite Image Super-Resolution Using Deep Learning**

## Project Objective

Develop a 2× super-resolution model for 4-band multispectral satellite imagery.

- **Input:** 10 m Sentinel-2 image patches
- **Input size:** 128 × 128 pixels
- **Input bands:** B, G, R, NIR
- **Target:** Paired 5 m reference imagery
- **Target size:** 256 × 256 pixels
- **Output:** 4-band 256 × 256 super-resolved image
- **Goal:** Preserve spatial, spectral, and radiometric information for downstream applications such as land-cover classification and NDVI analysis.

---

## Phase Status

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Project Setup | ✅ Completed |
| Phase 2 | Data Extraction | ✅ Completed |
| Phase 3 | Data Verification | ✅ Completed |
| Phase 4 | Data Quality Audit | ✅ Completed |
| Phase 5 | Data Preprocessing | ⏳ Pending |
| Phase 6 | Dataset Preparation | ⏳ Pending |
| Phase 7 | Model Development | ⏳ Pending |
| Phase 8 | Model Training | ⏳ Pending |
| Phase 9 | Model Evaluation | ⏳ Pending |
| Phase 10 | Final Analysis | ⏳ Pending |
| Phase 11 | Documentation & Finalization | ⏳ Pending |

---

# Phase 1 — Project Setup

**Status:** ✅ Completed

### Completed
- Created project repository and directory structure.
- Configured Python virtual environment.
- Established source, data, results, and scripts directories.
- Configured Git/GitHub workflow.
- Defined the project objective and overall development pipeline.

---

# Phase 2 — Data Extraction

**Status:** ✅ Completed

### Datasets
The project contains four satellite datasets:

| Dataset | TIFF Images | Index Records |
|---|---:|---:|
| ANJI | 4,624 | 2,312 |
| ARM | 31,718 | 15,859 |
| BAMBENW2 | 11,538 | 9,018 |
| ES-IC3XG | 17,644 | 8,822 |
| **Total** | **65,524** | **36,011** |

### Completed
- Extracted the available satellite imagery.
- Preserved the original extracted data.
- Verified TIFF readability.
- Confirmed the presence of dataset index files.
- Established the mapping between index paths and extracted filesystem paths.

---

# Phase 3 — Data Verification

**Status:** ✅ Completed

### Pair Verification

All 36,011 indexed 10 m / 5 m image pairs were verified for file existence.

| Dataset | Valid Pairs | Missing Pairs |
|---|---:|---:|
| ANJI | 2,312 | 0 |
| ARM | 15,859 | 0 |
| BAMBENW2 | 9,018 | 0 |
| ES-IC3XG | 8,822 | 0 |
| **Total** | **36,011** | **0** |

### Duplicate Verification

No duplicate 10 m paths, 5 m paths, or complete image pairs were found in the index files.

### Structural Verification

Representative image pairs were inspected using Rasterio to verify:

- 4 bands per image
- 10 m image dimensions of 128 × 128
- 5 m image dimensions of 256 × 256
- 2× spatial relationship between the paired images
- Matching CRS
- Matching spatial bounds
- Correct 10 m / 5 m spatial resolutions
- TIFF readability

Random samples from all four datasets also confirmed the expected 128 × 128 → 256 × 256 spatial relationship.

**Note:** Full pair existence was verified for all 36,011 records. Full Rasterio-based structural opening of every TIFF pair was not performed because of the high runtime cost; representative and random structural validation was used instead.

---

# Phase 4 — Data Quality Audit

**Status:** ✅ Completed

Phase 4 performed a full pixel-level quality audit across all **36,011 indexed image pairs** and their 4-band 10 m imagery.

### Audit Coverage

The audit included:

- Negative pixel analysis
- Zero pixel analysis
- NaN detection
- Positive infinity detection
- Negative infinity detection
- Per-band minimum and maximum values
- Per-band mean and standard deviation
- Per-image statistics
- Per-dataset statistics
- Date/scene-level analysis
- IQR-based statistical outlier screening

### Global Pixel Statistics

Across the audited 10 m imagery:

| Band | Total Pixels | Negative | Zero | NaN | +Inf | -Inf |
|---|---:|---:|---:|---:|---:|---:|
| B | 144,539,648 | 39,067 | 29,663 | 0 | 0 | 0 |
| G | 144,539,648 | 9,190 | 7,001 | 0 | 0 | 0 |
| R | 144,539,648 | 40,500 | 52,042 | 0 | 0 | 0 |
| NIR | 144,539,648 | 9,566 | 89,198 | 0 | 0 | 0 |

### Global Statistics

| Band | Min | Max | Mean | Std |
|---|---:|---:|---:|---:|
| B | -285 | 15,654 | 330.95 | 196.31 |
| G | -257 | 14,668 | 508.41 | 230.70 |
| R | -302 | 14,650 | 527.91 | 318.17 |
| NIR | -215 | 13,350 | 2,239.60 | 766.19 |

### Important Findings

- No NaN pixels were detected.
- No positive or negative infinity values were detected.
- Negative pixel values were present in all four bands.
- Zero-valued pixels were also present in all four bands.
- Negative and zero values were not uniformly distributed across datasets and acquisition dates.
- Some individual scenes contained noticeably higher proportions of negative or zero-valued pixels.
- These values were **not automatically classified as corrupted or invalid**, because the TIFF metadata does not define a NoData value and their physical interpretation requires further preprocessing analysis.

### TIFF Metadata

Representative images from all four datasets were inspected.

Observed characteristics:

- GeoTIFF format
- 4 bands
- 128 × 128 pixels
- 10 m spatial resolution
- `int16` pixel datatype
- No TIFF-level NoData value
- Dataset-specific projected coordinate reference systems

The absence of a TIFF-level NoData value means that zero and negative values cannot be automatically treated as missing data.

### Statistical Outlier Screening

An IQR-based screening method was applied to the **per-image band mean values**.

The method used:

- Q1
- Q3
- IQR = Q3 − Q1
- Lower bound = Q1 − 1.5 × IQR
- Upper bound = Q3 + 1.5 × IQR

Images outside these statistical bounds were identified as potential outliers.

These are **statistical outliers only** and are not automatically considered corrupted satellite images. Differences in land cover, acquisition date, geographic location, illumination, and scene characteristics can naturally produce different radiometric distributions.

Therefore, no images were deleted or modified based solely on the IQR screening.

### Phase 4 Output Files

The following audit results were generated:

```text
results/phase4/
├── per_dataset_pixel_statistics.csv
├── per_image_pixel_statistics.csv
└── iqr_outlier_summary.csv
```

### Data Preservation

- Original TIFF files were not modified.
- No original images were deleted.
- Quality-audit results were stored separately under `results/phase4/`.
- No preprocessing decision was made solely from the Phase 4 outlier screening.

---

# Phase 5 — Data Preprocessing

**Status:** ⏳ Pending

Planned work:

- Determine the preprocessing strategy for negative and zero-valued pixels.
- Define radiometric handling rules.
- Resample the 5 m reference imagery to the required training grid where necessary.
- Convert data to the required numerical format.
- Establish consistent spatial and spectral alignment.
- Define normalization using the training split only.
- Preserve the original data while generating processed data separately.

---

# Phase 6 — Dataset Preparation

**Status:** ⏳ Pending

Planned work:

- Build the final training dataset from all eligible datasets.
- Create training, validation, and test splits.
- Ensure spatial/data leakage is avoided.
- Generate LR/HR training pairs.
- Apply training-derived normalization statistics.
- Validate the prepared dataset before model training.

---

# Phase 7 — Model Development

**Status:** ⏳ Pending

Planned work:

- Develop the final 4-band 2× super-resolution CNN.
- Define model architecture.
- Configure input/output tensor dimensions.
- Define loss function and optimization strategy.
- Validate model forward-pass behavior.
- Prepare the training pipeline.

---

# Phase 8 — Model Training

**Status:** ⏳ Pending

Planned work:

- Train the final model using the prepared multi-dataset training set.
- Monitor training and validation loss.
- Save the best model checkpoint.
- Record training history and configuration.
- Ensure reproducibility of the training process.

---

# Phase 9 — Model Evaluation

**Status:** ⏳ Pending

Planned work:

- Evaluate the final model on the held-out test set.
- Calculate MAE, RMSE, PSNR, SSIM, and other appropriate metrics.
- Evaluate performance per spectral band.
- Compare predicted and reference imagery.
- Analyze radiometric and spectral fidelity.

---

# Phase 10 — Final Analysis

**Status:** ⏳ Pending

Planned work:

- Analyze model performance across datasets and scenes.
- Compare spectral preservation across B, G, R, and NIR.
- Analyze limitations and failure cases.
- Assess suitability for downstream applications.
- Prepare final quantitative and qualitative results.

---

# Phase 11 — Documentation & Finalization

**Status:** ⏳ Pending

Planned work:

- Finalize README and project documentation.
- Document preprocessing and model methodology.
- Document final experiments and evaluation results.
- Organize final result files.
- Review repository structure.
- Complete final project report and presentation material.

---

## Current Project Position

**Phase 4 is complete.**

The project has now completed dataset extraction, verification, and full data quality auditing across the four available datasets.

The next step is **Phase 5 — Data Preprocessing**, where the findings from the quality audit will be used to define the preprocessing and radiometric handling strategy before final dataset preparation and model development.