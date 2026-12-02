from pathlib import Path
import json

import numpy as np
import pandas as pd
import rasterio


# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(r"D:\Capstone-Project")

EXTRACTED_ROOT = PROJECT_ROOT / "data" / "extracted"
SPLIT_ROOT = PROJECT_ROOT / "data" / "prepared" / "splits"

OUTPUT_ROOT = PROJECT_ROOT / "data" / "prepared" / "dataset"

NORMALIZATION_PATH = (
    PROJECT_ROOT
    / "data"
    / "prepared"
    / "normalization"
    / "training_statistics.json"
)

DATASETS = [
    "ANJI",
    "ARM",
    "BAMBENW2",
    "ES-IC3XG",
]

SPLITS = [
    "train",
    "val",
    "test",
]

EXPECTED_SHAPES = {
    "lr": (4, 128, 128),
    "hr": (4, 256, 256),
}


# ============================================================
# PATH MAPPING
# ============================================================

def get_tiff_path(dataset, index_value):
    """
    Convert an index.csv path containing a .zip/ component
    into the corresponding extracted filesystem path.
    """

    dataset_root = (
        EXTRACTED_ROOT
        / dataset
        / dataset
    )

    value = str(index_value).strip()

    if ".zip/" in value:
        archive_part, internal_part = value.split(
            ".zip/",
            1
        )

        archive_name = Path(archive_part).name

        return (
            dataset_root
            / archive_name
            / internal_part
        )

    return dataset_root / value


# ============================================================
# NORMALIZATION
# ============================================================

def load_normalization_statistics():
    """
    Load the training-derived normalization statistics.
    """

    if not NORMALIZATION_PATH.exists():
        raise FileNotFoundError(
            "Training normalization statistics not found:\n"
            f"{NORMALIZATION_PATH}"
        )

    with open(
        NORMALIZATION_PATH,
        "r",
        encoding="utf-8"
    ) as f:
        statistics = json.load(f)

    if "mean" not in statistics:
        raise ValueError(
            "Normalization statistics do not contain 'mean'."
        )

    if "std" not in statistics:
        raise ValueError(
            "Normalization statistics do not contain 'std'."
        )

    mean = np.asarray(
        statistics["mean"],
        dtype=np.float32
    )

    std = np.asarray(
        statistics["std"],
        dtype=np.float32
    )

    if mean.shape != (4,):
        raise ValueError(
            f"Expected 4 normalization means, got {mean.shape}"
        )

    if std.shape != (4,):
        raise ValueError(
            f"Expected 4 normalization standard deviations, got {std.shape}"
        )

    if np.any(std <= 0):
        raise ValueError(
            "Normalization standard deviation contains "
            "zero or negative values."
        )

    print("\nTraining normalization statistics:")
    print(f"Mean: {mean.tolist()}")
    print(f"Std : {std.tolist()}")

    return mean, std


# ============================================================
# TIFF READING
# ============================================================

def read_tiff(path):
    """
    Read a 4-band TIFF as float32.
    """

    if not path.exists():
        raise FileNotFoundError(
            f"TIFF file does not exist:\n{path}"
        )

    with rasterio.open(path) as src:

        data = src.read()

        if data.shape[0] != 4:
            raise ValueError(
                f"Expected 4 bands but found "
                f"{data.shape[0]} bands:\n{path}"
            )

        return data.astype(np.float32)


# ============================================================
# INPUT VALIDATION
# ============================================================

def validate_pair_shapes(
    lr,
    hr,
    lr_path,
    hr_path
):
    """
    Validate the expected LR and HR tensor dimensions.
    """

    if lr.shape != EXPECTED_SHAPES["lr"]:
        raise ValueError(
            f"Invalid LR shape {lr.shape}; "
            f"expected {EXPECTED_SHAPES['lr']}:\n{lr_path}"
        )

    if hr.shape != EXPECTED_SHAPES["hr"]:
        raise ValueError(
            f"Invalid HR shape {hr.shape}; "
            f"expected {EXPECTED_SHAPES['hr']}:\n{hr_path}"
        )


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_image(image, mean, std):
    """
    Apply per-band standardization:

        normalized = (pixel - mean) / std
    """

    return (
        image
        - mean[:, None, None]
    ) / std[:, None, None]


# ============================================================
# WRITE TIFF
# ============================================================

def write_normalized_tiff(
    output_path,
    data,
    source_path
):
    """
    Write normalized data as float32 GeoTIFF while preserving
    the source spatial metadata.
    """

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with rasterio.open(source_path) as src:

        profile = src.profile.copy()

        profile.update(
            driver="GTiff",
            dtype="float32",
            count=4,
            compress="deflate"
        )

        with rasterio.open(
            output_path,
            "w",
            **profile
        ) as dst:

            dst.write(
                data.astype(np.float32)
            )


# ============================================================
# PROCESS ONE SPLIT
# ============================================================

def process_split(
    split,
    mean,
    std
):
    """
    Create the normalized LR and HR datasets for one split.
    """

    split_csv = SPLIT_ROOT / f"{split}.csv"

    if not split_csv.exists():
        raise FileNotFoundError(
            f"Split CSV not found:\n{split_csv}"
        )

    df = pd.read_csv(split_csv)

    required_columns = [
        "dataset",
        "lr_file",
        "hr_file",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{split}.csv is missing columns: "
            f"{missing_columns}"
        )

    lr_output_root = (
        OUTPUT_ROOT
        / split
        / "lr"
    )

    hr_output_root = (
        OUTPUT_ROOT
        / split
        / "hr"
    )

    success_count = 0

    print("\n" + "=" * 70)
    print(f"PROCESSING {split.upper()} SPLIT")
    print("=" * 70)

    total = len(df)

    for index, row in df.iterrows():

        dataset = str(row["dataset"]).strip()
        lr_file = str(row["lr_file"]).strip()
        hr_file = str(row["hr_file"]).strip()

        lr_source = get_tiff_path(
            dataset,
            lr_file
        )

        hr_source = get_tiff_path(
            dataset,
            hr_file
        )

        lr = read_tiff(lr_source)
        hr = read_tiff(hr_source)

        validate_pair_shapes(
            lr,
            hr,
            lr_source,
            hr_source
        )

        if not np.isfinite(lr).all():
            raise ValueError(
                f"LR contains NaN or Inf:\n{lr_source}"
            )

        if not np.isfinite(hr).all():
            raise ValueError(
                f"HR contains NaN or Inf:\n{hr_source}"
            )

        normalized_lr = normalize_image(
            lr,
            mean,
            std
        )

        normalized_hr = normalize_image(
            hr,
            mean,
            std
        )

        if not np.isfinite(normalized_lr).all():
            raise ValueError(
                f"Normalized LR contains NaN or Inf:\n"
                f"{lr_source}"
            )

        if not np.isfinite(normalized_hr).all():
            raise ValueError(
                f"Normalized HR contains NaN or Inf:\n"
                f"{hr_source}"
            )

        # Use the row index as a deterministic output identifier.
        output_id = f"{index:06d}"

        lr_output = (
            lr_output_root
            / dataset
            / f"{output_id}.tif"
        )

        hr_output = (
            hr_output_root
            / dataset
            / f"{output_id}.tif"
        )

        write_normalized_tiff(
            lr_output,
            normalized_lr,
            lr_source
        )

        write_normalized_tiff(
            hr_output,
            normalized_hr,
            hr_source
        )

        success_count += 1

        if success_count % 500 == 0:
            print(
                f"Processed {success_count}/{total}"
            )

    print(
        f"{split.capitalize()} successfully processed: "
        f"{success_count}/{total}"
    )

    return success_count


# ============================================================
# OUTPUT VALIDATION
# ============================================================

def validate_output_counts(expected_counts):
    """
    Verify that the expected number of LR and HR TIFF files
    were produced for every split.
    """

    print("\n" + "=" * 70)
    print("VALIDATING MODEL-READY OUTPUT COUNTS")
    print("=" * 70)

    for split in SPLITS:

        expected = expected_counts[split]

        lr_count = len(
            list(
                (
                    OUTPUT_ROOT
                    / split
                    / "lr"
                ).rglob("*.tif")
            )
        )

        hr_count = len(
            list(
                (
                    OUTPUT_ROOT
                    / split
                    / "hr"
                ).rglob("*.tif")
            )
        )

        print(
            f"{split:<5} "
            f"expected={expected:<6} "
            f"LR={lr_count:<6} "
            f"HR={hr_count}"
        )

        if lr_count != expected:
            raise ValueError(
                f"{split}: LR output count mismatch."
            )

        if hr_count != expected:
            raise ValueError(
                f"{split}: HR output count mismatch."
            )

    print("\nOutput count validation: PASS")


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("FINAL MODEL-READY DATASET CREATION")
    print("=" * 70)
        # --------------------------------------------------------
    # CLEAN PREVIOUS GENERATED MODEL-READY OUTPUTS
    # --------------------------------------------------------
    #
    # This directory contains only generated normalized data.
    # It is safe to recreate for the final Phase 6 run.
    #
    # Original data under data/extracted is never modified.
    # Phase 5 data under data/processed is never modified.
    # Split files and normalization statistics are preserved.

    if OUTPUT_ROOT.exists():

        import shutil

        print("\nRemoving previous generated model-ready dataset:")
        print(OUTPUT_ROOT)

        shutil.rmtree(OUTPUT_ROOT)

        print("Previous generated outputs removed.")

    OUTPUT_ROOT.mkdir(
        parents=True,
        exist_ok=True
    )
    print("\nSource data:")
    print("  LR: original 10 m imagery")
    print("  HR: original 5 m reference imagery")

    print("\nNormalization:")
    print("  Training-derived mean/std")
    print("  Same statistics applied to train/val/test")

    mean, std = load_normalization_statistics()

    expected_counts = {}

    for split in SPLITS:

        split_csv = SPLIT_ROOT / f"{split}.csv"

        if not split_csv.exists():
            raise FileNotFoundError(
                f"Missing split file:\n{split_csv}"
            )

        df = pd.read_csv(split_csv)

        expected_counts[split] = len(df)

    print("\nExpected split sizes:")

    for split in SPLITS:
        print(
            f"  {split:<5}: "
            f"{expected_counts[split]}"
        )

    total_expected = sum(
        expected_counts.values()
    )

    print(
        f"  total: {total_expected}"
    )

    if total_expected != 36011:
        raise ValueError(
            f"Expected 36,011 total pairs, "
            f"but split files contain {total_expected}."
        )

    for split in SPLITS:

        process_split(
            split,
            mean,
            std
        )

    validate_output_counts(
        expected_counts
    )

    print("\n" + "=" * 70)
    print("FINAL MODEL-READY DATASET CREATION: COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()