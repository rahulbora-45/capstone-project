# 4-Band Multispectral Satellite Image Super-Resolution

## Project Overview

This project develops a **2× multispectral satellite image super-resolution model** for Sentinel-2 imagery.

The model takes a 4-band **10 m resolution** image patch containing:

- Blue (B)
- Green (G)
- Red (R)
- Near-Infrared (NIR)

as input and predicts a paired **5 m resolution** reference image.

### Model Input and Output

```text
Input:
4-band Sentinel-2 image
10 m resolution
128 × 128 pixels

        ↓
   2× Super-Resolution CNN

        ↓

Output:
4-band image
5 m resolution
256 × 256 pixels
```

The primary objective is to improve spatial resolution while preserving **spectral and radiometric fidelity**, supporting potential downstream applications such as land-cover classification and NDVI analysis.

---

## Dataset

The project uses four extracted satellite-image datasets:

| Dataset | Index Records |
|---|---:|
| ANJI | 2,312 |
| ARM | 15,859 |
| BAMBENW2 | 9,018 |
| ES-IC3XG | 8,822 |
| **Total** | **36,011** |

Each index record represents a paired:

```text
10 m image → 5 m reference image
128 × 128  → 256 × 256
4 bands    → 4 bands
```

The original extracted data is preserved under:

```text
data/extracted/
```

Generated and processed data is kept separately from the original source data.

---

## Data Verification

Phase 3 verification has been completed.

### Pair Verification

All **36,011 / 36,011** indexed 10 m / 5 m pairs have corresponding files.

| Dataset | Records | Valid Pairs |
|---|---:|---:|
| ANJI | 2,312 | 2,312 |
| ARM | 15,859 | 15,859 |
| BAMBENW2 | 9,018 | 9,018 |
| ES-IC3XG | 8,822 | 8,822 |
| **Total** | **36,011** | **36,011** |

No duplicate 10 m records, 5 m records, or complete 10 m/5 m pairs were found.

Representative structural validation across all four datasets confirmed:

- 10 m dimensions: `128 × 128`
- 5 m dimensions: `256 × 256`
- 4 bands in both images
- 10 m spatial resolution for the 10 m imagery
- 5 m spatial resolution for the 5 m imagery
- Matching spatial bounds
- Valid CRS

The complete dataset has been verified for pair existence and index consistency. Structural Rasterio validation was performed on representative pairs rather than individually opening every TIFF pair.

---

## Project Pipeline

```text
Project Setup
      ↓
Data Extraction
      ↓
Data Verification
      ↓
Data Quality Audit
      ↓
Data Preprocessing
      ↓
Dataset Preparation
      ↓
Model Development
      ↓
Model Training
      ↓
Model Evaluation
      ↓
Final Analysis
      ↓
Documentation & Finalization
```

---

## Current Project Status

| Phase | Status |
|---|---|
| Phase 1 — Project Setup | ✅ Completed |
| Phase 2 — Data Extraction | ✅ Completed |
| Phase 3 — Data Verification | ✅ Completed |
| Phase 4 — Data Quality Audit | ⏳ Pending |
| Phase 5 — Data Preprocessing | ⏳ Pending |
| Phase 6 — Dataset Preparation | ⏳ Pending |
| Phase 7 — Model Development | ⏳ Pending |
| Phase 8 — Model Training | ⏳ Pending |
| Phase 9 — Model Evaluation | ⏳ Pending |
| Phase 10 — Final Analysis | ⏳ Pending |
| Phase 11 — Documentation & Finalization | ⏳ Pending |

---

## Next Step

The next stage is **Phase 4 — Data Quality Audit**.

The audit will cover the complete verified dataset and will examine:

- Negative pixel values
- Band-level pixel statistics
- Invalid or missing pixel values
- Radiometric ranges
- Cross-dataset consistency
- Potential anomalous scenes

Only after the quality audit will the project proceed to final preprocessing and model-ready dataset preparation.

---

## Important Development Note

Earlier preprocessing, dataset-preparation, and model-development experiments were performed on a **2,312-pair development subset**.

Those experiments are retained as development work and are **not treated as the final all-dataset results**.

The final pipeline will be rebuilt using the verified collection of **36,011 paired records** across all four datasets.

---

## Repository Structure

```text
Capstone-Project/
│
├── data/
│   ├── extracted/          # Original extracted datasets
│   ├── processed/          # Generated preprocessing outputs
│   └── prepared/           # Model-ready dataset
│
├── src/
│   ├── preprocessing/
│   └── models/
│
├── scripts/
│
├── results/
│   ├── model_training/
│   └── model_evaluation/
│
├── README.md
├── PHASE_TRACKER.md
└── PROJECT_ROADMAP.md
```

Original extracted data is preserved and is not modified by the preprocessing pipeline.