from pathlib import Path
import pandas as pd
import random


# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(r"D:\Capstone-Project")

EXTRACTED_ROOT = PROJECT_ROOT / "data" / "extracted"
OUTPUT_DIR = PROJECT_ROOT / "data" / "prepared" / "splits"

DATASETS = [
    "ANJI",
    "ARM",
    "BAMBENW2",
    "ES-IC3XG",
]

EXPECTED_DATASET_COUNTS = {
    "ANJI": 2312,
    "ARM": 15859,
    "BAMBENW2": 9018,
    "ES-IC3XG": 8822,
}

RANDOM_SEED = 42

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15


# ============================================================
# PATH MAPPING
# ============================================================

def get_tiff_path(dataset_root, index_value):
    """
    Convert an index.csv path containing a .zip/ component
    into the corresponding extracted filesystem path.
    """

    value = str(index_value).strip()

    if ".zip/" in value:
        archive_part, internal_part = value.split(".zip/", 1)

        archive_name = Path(archive_part).name

        return (
            dataset_root
            / archive_name
            / internal_part
        )

    return dataset_root / value


# ============================================================
# SPATIAL GROUP IDENTIFICATION
# ============================================================

def get_spatial_group(dataset, lr_file):
    """
    Extract the spatial/tile identifier from the LR filename.

    Example:

    BAMBENW2_0_2019-03-24_28PCA_b2b3b4b8_10m.tif

    The spatial index is:
        0

    The dataset name is included in the group key so that
    identical tile identifiers from different datasets cannot
    collide.
    """

    filename = Path(str(lr_file).split(".zip/")[-1]).name

    parts = filename.split("_")

    if len(parts) < 2:
        raise ValueError(
            f"Unable to determine spatial index from filename: {filename}"
        )

    spatial_index = parts[1]

    return f"{dataset}_{spatial_index}"


# ============================================================
# LOAD ALL PAIRS
# ============================================================

def load_all_pairs():
    """
    Read all four dataset index.csv files and create one
    complete 36,011-pair manifest.
    """

    records = []

    print("=" * 70)
    print("BUILDING FINAL ALL-DATASET PAIR MANIFEST")
    print("=" * 70)

    for dataset in DATASETS:

        dataset_root = EXTRACTED_ROOT / dataset / dataset
        index_path = dataset_root / "index.csv"

        if not index_path.exists():
            raise FileNotFoundError(
                f"index.csv not found for dataset {dataset}: {index_path}"
            )

        df = pd.read_csv(index_path, sep="\t")

        required_columns = [
            "b2b3b4b8_10m",
            "b2b3b4b8_05m",
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"{dataset}: missing required columns: {missing_columns}"
            )

        dataset_count = len(df)

        expected_count = EXPECTED_DATASET_COUNTS[dataset]

        if dataset_count != expected_count:
            raise ValueError(
                f"{dataset}: expected {expected_count} records "
                f"but found {dataset_count}"
            )

        print(f"\nDataset: {dataset}")
        print(f"Index records: {dataset_count}")

        for _, row in df.iterrows():

            lr_file = str(row["b2b3b4b8_10m"]).strip()
            hr_file = str(row["b2b3b4b8_05m"]).strip()

            lr_path = get_tiff_path(dataset_root, lr_file)
            hr_path = get_tiff_path(dataset_root, hr_file)

            if not lr_path.exists():
                raise FileNotFoundError(
                    f"LR file does not exist:\n{lr_path}"
                )

            if not hr_path.exists():
                raise FileNotFoundError(
                    f"HR file does not exist:\n{hr_path}"
                )

            spatial_group = get_spatial_group(
                dataset,
                lr_file
            )

            records.append(
                {
                    "dataset": dataset,
                    "lr_file": lr_file,
                    "hr_file": hr_file,
                    "spatial_group": spatial_group,
                }
            )

        print(f"Validated pairs: {dataset_count}")

    manifest = pd.DataFrame(records)

    return manifest


# ============================================================
# VALIDATE MANIFEST
# ============================================================

def validate_manifest(manifest):
    """
    Perform basic integrity checks before splitting.
    """

    print("\n" + "=" * 70)
    print("VALIDATING FINAL PAIR MANIFEST")
    print("=" * 70)

    expected_total = sum(EXPECTED_DATASET_COUNTS.values())

    actual_total = len(manifest)

    print(f"Expected total pairs : {expected_total}")
    print(f"Actual total pairs   : {actual_total}")

    if actual_total != expected_total:
        raise ValueError(
            f"Total pair count mismatch: "
            f"expected {expected_total}, got {actual_total}"
        )

    # Check duplicate LR files.
    duplicate_lr = manifest["lr_file"].duplicated().sum()

    # Check duplicate HR files.
    duplicate_hr = manifest["hr_file"].duplicated().sum()

    # Check duplicate LR-HR pairs.
    duplicate_pairs = manifest.duplicated(
        subset=["dataset", "lr_file", "hr_file"]
    ).sum()

    print(f"Duplicate LR files   : {duplicate_lr}")
    print(f"Duplicate HR files   : {duplicate_hr}")
    print(f"Duplicate pairs      : {duplicate_pairs}")

    if duplicate_lr != 0:
        raise ValueError("Duplicate LR files detected.")

    if duplicate_hr != 0:
        raise ValueError("Duplicate HR files detected.")

    if duplicate_pairs != 0:
        raise ValueError("Duplicate LR-HR pairs detected.")

    # Dataset count validation.
    dataset_counts = (
        manifest["dataset"]
        .value_counts()
        .sort_index()
    )

    print("\nDataset counts:")

    for dataset in DATASETS:

        actual = int(dataset_counts.get(dataset, 0))
        expected = EXPECTED_DATASET_COUNTS[dataset]

        print(
            f"  {dataset:<12} "
            f"expected={expected:<6} "
            f"actual={actual}"
        )

        if actual != expected:
            raise ValueError(
                f"{dataset}: dataset count mismatch."
            )

    print("\nManifest validation: PASS")


# ============================================================
# SPATIAL GROUP SPLIT
# ============================================================

def create_spatial_split(manifest):
    """
    Split complete spatial groups into train/validation/test.

    A spatial group is never allowed to appear in more than
    one split.
    """

    print("\n" + "=" * 70)
    print("CREATING SPATIAL GROUP SPLIT")
    print("=" * 70)

    random.seed(RANDOM_SEED)

    groups = sorted(
        manifest["spatial_group"].unique()
    )

    total_groups = len(groups)

    print(f"Total spatial groups: {total_groups}")

    shuffled_groups = groups.copy()

    random.shuffle(shuffled_groups)

    train_group_count = round(
        total_groups * TRAIN_RATIO
    )

    val_group_count = round(
        total_groups * VAL_RATIO
    )

    # Ensure all remaining groups go to test.
    test_group_count = (
        total_groups
        - train_group_count
        - val_group_count
    )

    train_groups = set(
        shuffled_groups[:train_group_count]
    )

    val_groups = set(
        shuffled_groups[
            train_group_count:
            train_group_count + val_group_count
        ]
    )

    test_groups = set(
        shuffled_groups[
            train_group_count + val_group_count:
        ]
    )

    if (
        len(train_groups)
        + len(val_groups)
        + len(test_groups)
        != total_groups
    ):
        raise ValueError(
            "Spatial group split does not account for all groups."
        )

    # Verify group-level separation.
    train_val_overlap = train_groups & val_groups
    train_test_overlap = train_groups & test_groups
    val_test_overlap = val_groups & test_groups

    if train_val_overlap:
        raise ValueError(
            f"Train/validation spatial leakage detected: "
            f"{train_val_overlap}"
        )

    if train_test_overlap:
        raise ValueError(
            f"Train/test spatial leakage detected: "
            f"{train_test_overlap}"
        )

    if val_test_overlap:
        raise ValueError(
            f"Validation/test spatial leakage detected: "
            f"{val_test_overlap}"
        )

    def assign_split(group):
        if group in train_groups:
            return "train"

        if group in val_groups:
            return "val"

        if group in test_groups:
            return "test"

        raise ValueError(
            f"Unknown spatial group: {group}"
        )

    manifest["split"] = manifest["spatial_group"].map(
        assign_split
    )

    print(f"Train spatial groups      : {len(train_groups)}")
    print(f"Validation spatial groups : {len(val_groups)}")
    print(f"Test spatial groups       : {len(test_groups)}")

    print("\nSpatial leakage check: PASS")

    return manifest


# ============================================================
# SPLIT VALIDATION
# ============================================================

def validate_split(manifest):
    """
    Validate record-level and spatial-group-level split integrity.
    """

    print("\n" + "=" * 70)
    print("VALIDATING FINAL DATASET SPLIT")
    print("=" * 70)

    expected_total = len(manifest)

    split_counts = (
        manifest["split"]
        .value_counts()
        .reindex(
            ["train", "val", "test"],
            fill_value=0
        )
    )

    print("\nOverall split counts:")

    for split in ["train", "val", "test"]:
        count = int(split_counts[split])
        percentage = count / expected_total * 100

        print(
            f"  {split:<6} "
            f"{count:>6} pairs "
            f"({percentage:6.2f}%)"
        )

    if int(split_counts.sum()) != expected_total:
        raise ValueError(
            "Split counts do not sum to total manifest count."
        )

    # Verify every spatial group belongs to exactly one split.
    group_split_counts = (
        manifest.groupby("spatial_group")["split"]
        .nunique()
    )

    leaked_groups = (
        group_split_counts[group_split_counts > 1]
    )

    if len(leaked_groups) != 0:
        raise ValueError(
            "Spatial leakage detected in final split."
        )

    print("\nSpatial group leakage: NONE")

    # Dataset-by-split counts.
    dataset_split_counts = pd.crosstab(
        manifest["dataset"],
        manifest["split"]
    ).reindex(
        index=DATASETS,
        columns=["train", "val", "test"],
        fill_value=0
    )

    print("\nDataset-wise split counts:")
    print(dataset_split_counts.to_string())

    print("\nFinal split validation: PASS")


# ============================================================
# SAVE OUTPUTS
# ============================================================

def save_outputs(manifest):
    """
    Save the complete manifest and individual split CSV files.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    all_pairs_path = OUTPUT_DIR / "all_pairs.csv"
    train_path = OUTPUT_DIR / "train.csv"
    val_path = OUTPUT_DIR / "val.csv"
    test_path = OUTPUT_DIR / "test.csv"

    # Save complete manifest.
    manifest.to_csv(
        all_pairs_path,
        index=False
    )

    # Save individual splits.
    manifest[
        manifest["split"] == "train"
    ].to_csv(
        train_path,
        index=False
    )

    manifest[
        manifest["split"] == "val"
    ].to_csv(
        val_path,
        index=False
    )

    manifest[
        manifest["split"] == "test"
    ].to_csv(
        test_path,
        index=False
    )

    print("\n" + "=" * 70)
    print("SPLIT FILES SAVED")
    print("=" * 70)

    print(f"All pairs : {all_pairs_path}")
    print(f"Train     : {train_path}")
    print(f"Validation: {val_path}")
    print(f"Test      : {test_path}")


# ============================================================
# MAIN
# ============================================================

def main():

    manifest = load_all_pairs()

    validate_manifest(manifest)

    manifest = create_spatial_split(manifest)

    validate_split(manifest)

    save_outputs(manifest)

    print("\n" + "=" * 70)
    print("PHASE 6 DATASET SPLIT PREPARATION: COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()