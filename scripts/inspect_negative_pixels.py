from pathlib import Path

import numpy as np
import pandas as pd
import rasterio


PROJECT_ROOT = Path(r"D:\Capstone-Project")
DATA_ROOT = PROJECT_ROOT / "data" / "extracted"
RESULTS_ROOT = PROJECT_ROOT / "results" / "phase4"
RESULTS_ROOT.mkdir(parents=True, exist_ok=True)

DATASETS = ["ANJI", "ARM", "BAMBENW2", "ES-IC3XG"]

BANDS = {
    1: "B",
    2: "G",
    3: "R",
    4: "NIR",
}


def get_tiff_path(root, value):
    parts = value.split(".zip/", 1)
    return root / Path(parts[0]).name / Path(parts[1])


def audit_image(path):
    result = {}

    with rasterio.open(path) as src:
        for band_number, band_name in BANDS.items():
            data = src.read(band_number).astype(np.float64)

            result[band_name] = {
                "total": data.size,
                "negative": int(np.count_nonzero(data < 0)),
                "zero": int(np.count_nonzero(data == 0)),
                "nan": int(np.count_nonzero(np.isnan(data))),
                "pos_inf": int(np.count_nonzero(np.isposinf(data))),
                "neg_inf": int(np.count_nonzero(np.isneginf(data))),
                "min": float(np.min(data)),
                "max": float(np.max(data)),
                "mean": float(np.mean(data)),
                "std": float(np.std(data)),
            }

    return result


def main():
    print("Phase 4 - Image-Level Pixel Audit")
    print("=" * 70)

    MAX_IMAGES_PER_DATASET = None

    all_dataset_results = []
    all_image_results = []

    for dataset in DATASETS:
        dataset_root = DATA_ROOT / dataset / dataset
        index_path = dataset_root / "index.csv"

        df = pd.read_csv(index_path, sep="\t")

        if MAX_IMAGES_PER_DATASET is not None:
            df = df.head(MAX_IMAGES_PER_DATASET)

        print(f"\n{'=' * 70}")
        print(f"Dataset: {dataset}")
        print(f"Images audited: {len(df)}")
        print(f"{'=' * 70}")

        totals = {
            band: {
                "total": 0,
                "negative": 0,
                "zero": 0,
                "nan": 0,
                "pos_inf": 0,
                "neg_inf": 0,
                "min": np.inf,
                "max": -np.inf,
                "sum": 0.0,
                "sum_sq": 0.0,
            }
            for band in BANDS.values()
        }

        for i, (_, row) in enumerate(df.iterrows(), start=1):
            path = get_tiff_path(dataset_root, row.iloc[1])

            print(f"  [{i}/{len(df)}] {path.name}")

            result = audit_image(path)

            image_record = {
                "dataset": dataset,
                "image": path.name,
            }

            for band in BANDS.values():
                r = result[band]
                t = totals[band]

                image_record[f"{band}_min"] = r["min"]
                image_record[f"{band}_max"] = r["max"]
                image_record[f"{band}_mean"] = r["mean"]
                image_record[f"{band}_std"] = r["std"]
                image_record[f"{band}_negative"] = r["negative"]
                image_record[f"{band}_zero"] = r["zero"]
                image_record[f"{band}_nan"] = r["nan"]
                image_record[f"{band}_pos_inf"] = r["pos_inf"]
                image_record[f"{band}_neg_inf"] = r["neg_inf"]

                t["total"] += r["total"]
                t["negative"] += r["negative"]
                t["zero"] += r["zero"]
                t["nan"] += r["nan"]
                t["pos_inf"] += r["pos_inf"]
                t["neg_inf"] += r["neg_inf"]

                t["min"] = min(t["min"], r["min"])
                t["max"] = max(t["max"], r["max"])

                t["sum"] += r["mean"] * r["total"]

                t["sum_sq"] += (
                    (r["std"] ** 2 + r["mean"] ** 2)
                    * r["total"]
                )

            all_image_results.append(image_record)

        print("\nDataset Summary:")
        print(
            "Band | Total | Negative | Zero | NaN | +Inf | -Inf | "
            "Min | Max | Mean | Std"
        )

        for band in BANDS.values():
            t = totals[band]

            mean = t["sum"] / t["total"]

            variance = (t["sum_sq"] / t["total"]) - (mean ** 2)
            variance = max(variance, 0.0)

            std = np.sqrt(variance)

            all_dataset_results.append({
                "dataset": dataset,
                "band": band,
                "total_pixels": t["total"],
                "negative_pixels": t["negative"],
                "zero_pixels": t["zero"],
                "nan_pixels": t["nan"],
                "positive_inf_pixels": t["pos_inf"],
                "negative_inf_pixels": t["neg_inf"],
                "min": t["min"],
                "max": t["max"],
                "mean": mean,
                "std": std,
            })

            print(
                f"{band:>4} | "
                f"{t['total']:>9} | "
                f"{t['negative']:>8} | "
                f"{t['zero']:>5} | "
                f"{t['nan']:>3} | "
                f"{t['pos_inf']:>4} | "
                f"{t['neg_inf']:>4} | "
                f"{t['min']:>8.2f} | "
                f"{t['max']:>8.2f} | "
                f"{mean:>10.2f} | "
                f"{std:>10.2f}"
            )

    dataset_output = (
        RESULTS_ROOT / "per_dataset_pixel_statistics.csv"
    )

    image_output = (
        RESULTS_ROOT / "per_image_pixel_statistics.csv"
    )

    pd.DataFrame(all_dataset_results).to_csv(
        dataset_output,
        index=False,
    )

    pd.DataFrame(all_image_results).to_csv(
        image_output,
        index=False,
    )

    print("\nAudit results saved:")
    print(dataset_output)
    print(image_output)


if __name__ == "__main__":
    main()