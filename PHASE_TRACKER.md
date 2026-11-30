# Project Phase Tracker

## Project
**4-Band Multispectral Satellite Image Super-Resolution**

**Objective:**  
Develop a 2× super-resolution model that takes 4-band Sentinel-2 10 m image patches (`128 × 128`) as input and predicts paired 5 m reference images (`256 × 256`), while preserving spectral and radiometric fidelity for downstream land-cover classification and NDVI analysis.

**Bands:** B, G, R, NIR

---

## Phase Status

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Project Setup | ✅ Completed |
| Phase 2 | Data Extraction | ✅ Completed |
| Phase 3 | Data Verification | ✅ Completed |
| Phase 4 | Data Quality Audit | ⏳ Pending |
| Phase 5 | Data Preprocessing | ⏳ Pending |
| Phase 6 | Dataset Preparation | ⏳ Pending |
| Phase 7 | Model Development | ⏳ Pending |
| Phase 8 | Model Training | ⏳ Pending |
| Phase 9 | Model Evaluation | ⏳ Pending |
| Phase 10 | Final Analysis | ⏳ Pending |
| Phase 11 | Documentation & Finalization | ⏳ Pending |

---

## Phase 1 — Project Setup
**Status:** ✅ Completed

- Repository initialized.
- Project structure established.
- Python virtual environment configured.
- Required dependencies configured.
- Git/GitHub repository established.

---

## Phase 2 — Data Extraction
**Status:** ✅ Completed

Extracted source datasets:

| Dataset | TIFF Files |
|---|---:|
| ANJI | 4,624 |
| ARM | 31,718 |
| BAMBENW2 | 9,018+ |
| ES-IC3XG | 17,644 |
| **Total** | **65,524** |

All extracted datasets were checked for TIFF readability during the extraction/verification workflow.

---

## Phase 3 — Data Verification
**Status:** ✅ Completed

Verified the 10 m / 5 m pair records across all four datasets.

| Dataset | Index Records | Valid 10 m / 5 m Pairs |
|---|---:|---:|
| ANJI | 2,312 | 2,312 |
| ARM | 15,859 | 15,859 |
| BAMBENW2 | 9,018 | 9,018 |
| ES-IC3XG | 8,822 | 8,822 |
| **Total** | **36,011** | **36,011** |

Verification results:

- 36,011 / 36,011 indexed pairs have corresponding 10 m and 5 m files.
- No duplicate 10 m records.
- No duplicate 5 m records.
- No duplicate 10 m / 5 m pairs.
- Representative pairs from all four datasets were structurally validated.
- Representative pairs confirmed:
  - 10 m: `128 × 128`
  - 5 m: `256 × 256`
  - 4 bands for both images
  - 10 m resolution for the 10 m product
  - 5 m resolution for the 5 m product
  - Matching spatial bounds
  - Valid CRS

**Important:** The full 36,011 pairs were verified for file existence and index consistency. Structural Rasterio validation was performed on representative pairs rather than opening every TIFF pair individually.

---

## Phase 4 — Data Quality Audit
**Status:** ⏳ Pending

The next phase will perform dataset-wide quality auditing, including:

- Negative pixel analysis.
- Pixel-value/radiometric range analysis.
- Band-level statistics.
- Missing/invalid data checks.
- Cross-dataset consistency checks.
- Identification of potential outliers or anomalous scenes.

The audit will cover all four datasets:

- ANJI
- ARM
- BAMBENW2
- ES-IC3XG

---

## Phase 5 — Data Preprocessing
**Status:** ⏳ Pending

Planned preprocessing:

- Convert required data to the model-ready format.
- Resample paired 5 m imagery where required for preprocessing operations.
- Preserve the original extracted data.
- Generate processed data separately.
- Validate preprocessing outputs.
- Maintain the required 4-band B/G/R/NIR representation.

---

## Phase 6 — Dataset Preparation
**Status:** ⏳ Pending

Planned dataset preparation:

- Create train/validation/test splits.
- Prevent spatial leakage between splits.
- Generate model-ready LR/HR pairs.
- Calculate normalization statistics using the training split only.
- Apply consistent normalization to LR and HR data.
- Generate dataset manifests.

The final dataset preparation will be based on the verified multi-dataset collection rather than the earlier 2,312-pair development subset.

---

## Phase 7 — Model Development
**Status:** ⏳ Pending

Develop the final 4-band 2× multispectral super-resolution CNN.

Target model:

- Input: `(4, 128, 128)`
- Output: `(4, 256, 256)`
- Bands: B, G, R, NIR
- 2× spatial upscaling
- Spectral/radiometric fidelity as a key objective

Earlier model-development experiments on the 2,312-pair development dataset are treated as development results and will not be considered the final all-dataset model results.

---

## Phase 8 — Model Training
**Status:** ⏳ Pending

Train the finalized model using the prepared multi-dataset training split.

Training configuration will be finalized after Phases 4–7 are completed.

---

## Phase 9 — Model Evaluation
**Status:** ⏳ Pending

Evaluate the final trained model on the held-out test set using appropriate image-quality and spectral/radiometric metrics.

Planned metrics include:

- MAE
- RMSE
- PSNR
- SSIM
- Per-band performance
- Original radiometric-space performance

---

## Phase 10 — Final Analysis
**Status:** ⏳ Pending

Analyze:

- Overall model performance.
- Per-band performance.
- Spectral fidelity.
- Radiometric fidelity.
- Visual quality of super-resolved outputs.
- Model limitations.
- Potential suitability for downstream land-cover classification and NDVI analysis.

---

## Phase 11 — Documentation & Finalization
**Status:** ⏳ Pending

Final tasks:

- Update README.
- Complete project documentation.
- Document final dataset and preprocessing pipeline.
- Document final model architecture and training configuration.
- Document final evaluation results.
- Organize generated outputs.
- Final repository cleanup.
- Final Git commit and push.