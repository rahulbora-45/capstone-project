# Multispectral Satellite Image Super-Resolution

## Project Overview

This project focuses on developing a deep learning-based **2× super-resolution model for multispectral satellite imagery**.

The model will take 4-band Sentinel-2 imagery at **10 m spatial resolution** and generate corresponding **5 m spatial-resolution imagery** while preserving spectral and radiometric information.

### Input

- Spatial resolution: 10 m
- Image size: 128 × 128
- Spectral bands: B, G, R, NIR
- Number of channels: 4

### Target

- Spatial resolution: 5 m
- Image size: 256 × 256
- Spectral bands: B, G, R, NIR
- Number of channels: 4

### Super-Resolution Task

```text
10 m Input
128 × 128 × 4
       │
       │ 2× Super-Resolution
       ▼
5 m Output
256 × 256 × 4
```

The final objective is to preserve useful spatial, spectral, and radiometric information for potential downstream applications such as:

- Land-cover classification
- NDVI analysis
- Multispectral image analysis

---

# Dataset

The project currently contains four satellite datasets:

| Dataset | TIFF Images | Index Records |
|---|---:|---:|
| ANJI | 4,624 | 2,312 |
| ARM | 31,718 | 15,859 |
| BAMBENW2 | 11,538 | 9,018 |
| ES-IC3XG | 17,644 | 8,822 |
| **Total** | **65,524** | **36,011** |

The index records represent the available 10 m / 5 m image-pair records used for verification and subsequent processing.

---

# Project Pipeline

The project is organized into the following phases:

1. Project Setup
2. Data Extraction
3. Data Verification
4. Data Quality Audit
5. Data Preprocessing
6. Dataset Preparation
7. Model Development
8. Model Training
9. Model Evaluation
10. Final Analysis
11. Documentation & Finalization

---

# Phase 1 — Project Setup

**Status: ✅ Completed**

Completed:

- Project repository setup
- Python environment setup
- Project directory structure
- Git/GitHub configuration
- Initial project objective and pipeline definition

---

# Phase 2 — Data Extraction

**Status: ✅ Completed**

The four datasets were extracted and checked for TIFF readability.

Total extracted TIFF images:

**65,524**

The original extracted data has been preserved and is not modified during subsequent processing.

---

# Phase 3 — Data Verification

**Status: ✅ Completed**

All **36,011 indexed image-pair records** were checked for file existence.

| Dataset | Valid Pairs | Missing Pairs |
|---|---:|---:|
| ANJI | 2,312 | 0 |
| ARM | 15,859 | 0 |
| BAMBENW2 | 9,018 | 0 |
| ES-IC3XG | 8,822 | 0 |
| **Total** | **36,011** | **0** |

### Duplicate Check

No duplicate:

- 10 m image paths
- 5 m image paths
- complete 10 m / 5 m pairs

were found in the dataset indexes.

### Structural Verification

Representative pairs from all four datasets were inspected using Rasterio.

The checks confirmed:

- 4 spectral bands
- 10 m images of 128 × 128 pixels
- 5 m images of 256 × 256 pixels
- 2× spatial relationship
- Matching CRS
- Matching spatial bounds
- Correct 10 m / 5 m resolutions
- Readable TIFF files

Random samples from each dataset also confirmed the expected spatial dimensions.

**Verification note:** File existence was checked for all 36,011 indexed pairs. Because opening every TIFF pair structurally is computationally expensive, full Rasterio structural validation was not performed for every pair. Representative and random structural checks were used instead.

---

# Phase 4 — Data Quality Audit

**Status: ✅ Completed**

A complete pixel-level quality audit was performed across all **36,011 indexed image-pair records**.

The audit focused on the 10 m 4-band imagery and examined:

- Negative pixels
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
- Statistical outlier screening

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

### Main Findings

- No NaN values were detected.
- No positive or negative infinity values were detected.
- Negative values occur in all four spectral bands.
- Zero-valued pixels occur in all four spectral bands.
- The frequency of negative and zero values varies across datasets and acquisition dates.
- Some scenes contain substantially higher proportions of these values.
- Negative and zero values were **not automatically treated as invalid pixels**.

This distinction is important because the TIFF metadata does not define a NoData value. Therefore, zero and negative values require further interpretation during preprocessing rather than automatic deletion or replacement.

---

## TIFF Metadata Audit

Representative TIFF files from all four datasets were inspected.

The images were found to have:

- GeoTIFF format
- 4 bands
- 128 × 128 dimensions
- 10 m spatial resolution
- `int16` pixel datatype
- No TIFF-level NoData value
- Dataset-specific projected CRS

Because no TIFF-level NoData value is defined, zero-valued and negative pixels cannot automatically be assumed to represent missing data.

---

## Statistical Outlier Screening

An IQR-based screening procedure was applied to per-image band mean values.

The screening used:

```text
IQR = Q3 - Q1

Lower Bound = Q1 - 1.5 × IQR

Upper Bound = Q3 + 1.5 × IQR
```

Images whose per-band mean fell outside these bounds were flagged as statistical outliers.

These results are used for **screening and investigation**, not automatic data removal.

Satellite images can naturally have different radiometric distributions because of:

- Geographic location
- Land-cover composition
- Acquisition date
- Illumination conditions
- Scene characteristics

Therefore, the IQR results do not by themselves indicate corrupted imagery.

No original TIFF images were deleted or modified based solely on this statistical screening.

---

## Phase 4 Results

The following files were generated:

```text
results/
└── phase4/
    ├── per_dataset_pixel_statistics.csv
    ├── per_image_pixel_statistics.csv
    └── iqr_outlier_summary.csv
```

### `per_dataset_pixel_statistics.csv`

Contains aggregated pixel statistics for each dataset and spectral band.

### `per_image_pixel_statistics.csv`

Contains per-image statistics for B, G, R, and NIR, including:

- Minimum
- Maximum
- Mean
- Standard deviation
- Negative pixel count
- Zero pixel count
- NaN count
- Positive infinity count
- Negative infinity count

### `iqr_outlier_summary.csv`

Contains the IQR-based statistical screening results for per-image band means.

---

# Data Preservation

The project follows a data-preservation approach:

- Original extracted TIFF files are preserved.
- Original dataset indexes are preserved.
- Audit results are stored separately.
- Generated preprocessing data will be stored separately from original data.
- Statistical outlier detection does not automatically modify source imagery.

---

# Current Project Status

| Phase | Status |
|---|---|
| Phase 1 — Project Setup | ✅ Completed |
| Phase 2 — Data Extraction | ✅ Completed |
| Phase 3 — Data Verification | ✅ Completed |
| Phase 4 — Data Quality Audit | ✅ Completed |
| Phase 5 — Data Preprocessing | ⏳ Pending |
| Phase 6 — Dataset Preparation | ⏳ Pending |
| Phase 7 — Model Development | ⏳ Pending |
| Phase 8 — Model Training | ⏳ Pending |
| Phase 9 — Model Evaluation | ⏳ Pending |
| Phase 10 — Final Analysis | ⏳ Pending |
| Phase 11 — Documentation & Finalization | ⏳ Pending |

---

# Next Step — Phase 5: Data Preprocessing

The next phase will use the findings from the Phase 4 quality audit to define the preprocessing strategy.

The main objectives are:

1. Determine how negative and zero-valued pixels should be handled.
2. Establish the radiometric preprocessing strategy.
3. Prepare consistently aligned 10 m / 5 m image pairs.
4. Generate processed data without modifying the original dataset.
5. Define normalization using the appropriate training data.
6. Validate the processed data before dataset preparation.

After Phase 5, the project will proceed to final dataset preparation, model development, training, and evaluation.

---

# Repository Structure

```text
Capstone-Project/
│
├── data/
│   ├── extracted/
│   │   ├── ANJI/
│   │   ├── ARM/
│   │   ├── BAMBENW2/
│   │   └── ES-IC3XG/
│   │
│   ├── processed/
│   └── prepared/
│
├── results/
│   └── phase4/
│       ├── per_dataset_pixel_statistics.csv
│       ├── per_image_pixel_statistics.csv
│       └── iqr_outlier_summary.csv
│
├── scripts/
│
├── src/
│   ├── preprocessing/
│   └── models/
│
├── PHASE_TRACKER.md
├── README.md
└── PROJECT_ROADMAP.md
```

---

# Important Development Note

Earlier model-development experiments were performed on a smaller development subset of **2,312 ANJI pairs**.

Those experiments were useful for validating the preprocessing and model pipeline, but they are **not considered the final multi-dataset training results**.

The final pipeline will be rebuilt using the verified datasets and the preprocessing strategy established in Phases 4–6.