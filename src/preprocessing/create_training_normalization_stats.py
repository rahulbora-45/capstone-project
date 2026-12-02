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

SPLIT_ROOT = (
    PROJECT_ROOT
    / "data"
    / "prepared"
    / "splits"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "prepared"
    / "normalization"
)

OUTPUT_PATH = (
    OUTPUT_DIR
    / "training_statistics.json"
)

DATASETS = [
    "ANJI",
    "ARM",
    "BAMBENW2",
    "ES-IC3XG",
]

BANDS = [
    "B",
    "G",
    "R",
    "NIR",
]

EXPECTED_LR_SHAPE = (4, 128, 128)
EXPECTED_HR_SHAPE = (4, 256, 256)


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

        archive_name = Path(
            archive_part
        ).name

        return (
            dataset_root
            / archive_name
            / internal_part
        )

    return dataset_root / value


# ============================================================
# STATISTICS ACCUMULATOR
# ============================================================

class RunningStatistics:
    """
    Numerically stable running statistics accumulator.

    Tracks:
        count
        sum
        sum of squares
        minimum
        maximum
    """

    def __init__(self):
        self.count = 0
        self.sum = np.zeros(4, dtype=np.float64)
        self.sum_sq = np.zeros(4, dtype=np.float64)
        self.minimum = np.full(
            4,
            np.inf,
            dtype=np.float64
        )
        self.maximum = np.full(
            4,
            -np.inf,
            dtype=np.float64
        )

    def update(self, data):
        """
        Update statistics from a 4-band image.
        """

        if data.shape[0] != 4:
            raise ValueError(
                f"Expected 4 bands, got {data.shape}"
            )

        data = data.astype(
            np.float64,
            copy=False
        )

        flattened = data.reshape(
            4,
            -1
        )

        if not np.isfinite(flattened).all():
            raise ValueError(
                "Training image contains NaN or Inf."
            )

        self.count += flattened.shape[1]

        self.sum += flattened.sum(
            axis=1
        )

        self.sum_sq += np.square(
            flattened
        ).sum(axis=1)

        self.minimum = np.minimum(
            self.minimum,
            flattened.min(axis=1)
        )

        self.maximum = np.maximum(
            self.maximum,
            flattened.max(axis=1)
        )

    def finalize(self):
        """
        Calculate mean and standard deviation.
        """

        if self.count == 0:
            raise ValueError(
                "No pixels were accumulated."
            )

        mean = self.sum / self.count

        variance = (
            self.sum_sq / self.count
            - np.square(mean)
        )

        # Protect against tiny floating-point negative values.
        variance = np.maximum(
            variance,
            0.0
        )

        std = np.sqrt(
            variance
        )

        return {
            "count": int(self.count),
            "mean": mean.tolist(),
            "std": std.tolist(),
            "min": self.minimum.tolist(),
            "max": self.maximum.tolist(),
        }


# ============================================================
# READ IMAGE
# ============================================================

def read_image(path):
    """
    Read a TIFF as float32 and validate its shape.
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
            f"{data.shape[0]}:\n{path}"
        )

    return data.astype(
        np.float32
    )


# ============================================================
# PROCESS TRAINING DATA
# ============================================================

def calculate_training_statistics():
    """
    Calculate statistics using ONLY the training split.

    LR and HR statistics are calculated independently first,
    then shared statistics are calculated from the combined
    LR + HR training pixels.

    The shared statistics are used for both LR and HR so that
    the model operates in the same normalized radiometric space.
    """

    train_csv = (
        SPLIT_ROOT
        / "train.csv"
    )

    if not train_csv.exists():
        raise FileNotFoundError(
            f"Training split not found:\n{train_csv}"
        )

    train_df = pd.read_csv(
        train_csv
    )

    required_columns = [
        "dataset",
        "lr_file",
        "hr_file",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in train_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Training CSV is missing columns: "
            f"{missing_columns}"
        )

    print("=" * 70)
    print("CALCULATING TRAINING NORMALIZATION STATISTICS")
    print("=" * 70)

    print(
        f"\nTraining pairs: {len(train_df)}"
    )

    lr_stats = RunningStatistics()
    hr_stats = RunningStatistics()

    dataset_counts = (
        train_df["dataset"]
        .value_counts()
        .sort_index()
    )

    print("\nTraining pairs by dataset:")

    for dataset in DATASETS:

        count = int(
            dataset_counts.get(
                dataset,
                0
            )
        )

        print(
            f"  {dataset:<12}: {count}"
        )

    print("\nProcessing training images...")

    total = len(train_df)

    for index, row in train_df.iterrows():

        dataset = str(
            row["dataset"]
        ).strip()

        lr_file = str(
            row["lr_file"]
        ).strip()

        hr_file = str(
            row["hr_file"]
        ).strip()

        lr_path = get_tiff_path(
            dataset,
            lr_file
        )

        hr_path = get_tiff_path(
            dataset,
            hr_file
        )

        lr = read_image(
            lr_path
        )

        hr = read_image(
            hr_path
        )

        if lr.shape != EXPECTED_LR_SHAPE:
            raise ValueError(
                f"Invalid LR shape {lr.shape}:\n"
                f"{lr_path}"
            )

        if hr.shape != EXPECTED_HR_SHAPE:
            raise ValueError(
                f"Invalid HR shape {hr.shape}:\n"
                f"{hr_path}"
            )

        lr_stats.update(
            lr
        )

        hr_stats.update(
            hr
        )

        processed = index + 1

        if processed % 500 == 0:
            print(
                f"Processed "
                f"{processed}/{total} "
                f"training pairs"
            )

    print(
        f"Processed {total}/{total} training pairs"
    )

    # --------------------------------------------------------
    # Finalize independent statistics
    # --------------------------------------------------------

    lr_final = lr_stats.finalize()
    hr_final = hr_stats.finalize()

    # --------------------------------------------------------
    # Combined/shared statistics
    # --------------------------------------------------------

    combined = RunningStatistics()

    # Reconstructing combined statistics from sums would be
    # possible, but explicitly combining the accumulators keeps
    # the calculation clear.

    combined.count = (
        lr_stats.count
        + hr_stats.count
    )

    combined.sum = (
        lr_stats.sum
        + hr_stats.sum
    )

    combined.sum_sq = (
        lr_stats.sum_sq
        + hr_stats.sum_sq
    )

    combined.minimum = np.minimum(
        lr_stats.minimum,
        hr_stats.minimum
    )

    combined.maximum = np.maximum(
        lr_stats.maximum,
        hr_stats.maximum
    )

    shared_final = combined.finalize()

    # --------------------------------------------------------
    # Build final JSON
    # --------------------------------------------------------

    statistics = {
        "dataset": (
            "Bengaluru satellite "
            "super-resolution dataset"
        ),
        "datasets": DATASETS,
        "training_pairs": len(train_df),
        "bands": BANDS,
        "band_order": BANDS,
        "normalization": (
            "per-band standardization"
        ),
        "formula": (
            "normalized = "
            "(pixel - mean) / std"
        ),
        "statistics_source": (
            "training split only"
        ),
        "shared_lr_hr_statistics": True,
        "clipping": False,

        "lr_statistics": lr_final,
        "hr_statistics": hr_final,

        "mean": shared_final["mean"],
        "std": shared_final["std"],
        "min": shared_final["min"],
        "max": shared_final["max"],

        "total_training_pixels_lr": (
            lr_final["count"]
        ),
        "total_training_pixels_hr": (
            hr_final["count"]
        ),
        "total_training_pixels_combined": (
            shared_final["count"]
        ),
    }

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            statistics,
            f,
            indent=4
        )

    # --------------------------------------------------------
    # Print summary
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("TRAINING NORMALIZATION STATISTICS")
    print("=" * 70)

    print("\nBand order:")
    print(BANDS)

    print("\nShared mean:")
    print(
        shared_final["mean"]
    )

    print("\nShared std:")
    print(
        shared_final["std"]
    )

    print("\nShared minimum:")
    print(
        shared_final["min"]
    )

    print("\nShared maximum:")
    print(
        shared_final["max"]
    )

    print("\nLR training pixels:")
    print(
        lr_final["count"]
    )

    print("\nHR training pixels:")
    print(
        hr_final["count"]
    )

    print("\nStatistics saved to:")
    print(OUTPUT_PATH)

    print("\nTraining-only normalization: PASS")


# ============================================================
# MAIN
# ============================================================

def main():
    calculate_training_statistics()


if __name__ == "__main__":
    main()