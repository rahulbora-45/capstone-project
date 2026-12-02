from pathlib import Path

import pandas as pd
import rasterio
from rasterio.enums import Resampling


PROJECT_ROOT = Path(r"D:\Capstone-Project")

EXTRACTED_ROOT = PROJECT_ROOT / "data" / "extracted"
OUTPUT_ROOT = PROJECT_ROOT / "data" / "processed" / "resampled_05m_to_10m_final"

DATASETS = [
    "ANJI",
    "ARM",
    "BAMBENW2",
    "ES-IC3XG",
]


def get_tiff_path(dataset_root: Path, value: str) -> Path:
    """
    Convert an index path containing '.zip/' into the corresponding
    extracted filesystem path.
    """

    value = str(value)

    if ".zip/" not in value:
        raise ValueError(f"Unexpected index path format: {value}")

    archive_part, internal_part = value.split(".zip/", 1)

    archive_name = Path(archive_part).name + ".zip"
    extracted_folder = archive_name.replace(".zip", "")

    return (
        dataset_root
        / extracted_folder
        / Path(internal_part)
    )


def resample_pair(
    input_05m: Path,
    reference_10m: Path,
    output_path: Path,
):
    """
    Resample a 5m 4-band image onto the corresponding 10m grid.
    Output is float32.
    """

    with rasterio.open(input_05m) as src_05m, \
         rasterio.open(reference_10m) as src_10m:

        if src_05m.count != 4:
            raise ValueError(
                f"Expected 4 bands in 05m image, found {src_05m.count}"
            )

        if src_10m.count != 4:
            raise ValueError(
                f"Expected 4 bands in 10m image, found {src_10m.count}"
            )

        if src_05m.crs != src_10m.crs:
            raise ValueError(
                f"CRS mismatch: 05m={src_05m.crs}, "
                f"10m={src_10m.crs}"
            )

        if src_05m.bounds != src_10m.bounds:
            raise ValueError(
                "Spatial bounds mismatch between 05m and 10m images"
            )

        profile = src_05m.profile.copy()

        profile.update(
            driver="GTiff",
            height=src_10m.height,
            width=src_10m.width,
            transform=src_10m.transform,
            crs=src_10m.crs,
            count=4,
            dtype="float32",
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with rasterio.open(output_path, "w", **profile) as dst:

            for band in range(1, 5):

                data = src_05m.read(
                    band,
                    out_shape=(
                        src_10m.height,
                        src_10m.width,
                    ),
                    resampling=Resampling.bilinear,
                ).astype("float32")

                dst.write(data, band)


def main():

    print("=" * 70)
    print("PHASE 5 — FINAL 5m → 10m PREPROCESSING")
    print("=" * 70)
    print()

    if not EXTRACTED_ROOT.exists():
        raise FileNotFoundError(
            f"Extracted data directory not found: {EXTRACTED_ROOT}"
        )

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    overall_success = 0
    overall_failed = 0

    for dataset in DATASETS:

        print("=" * 70)
        print(f"DATASET: {dataset}")
        print("=" * 70)

        dataset_root = EXTRACTED_ROOT / dataset / dataset
        index_path = dataset_root / "index.csv"

        if not index_path.exists():
            print(f"ERROR: index.csv not found: {index_path}")
            overall_failed += 1
            continue

        df = pd.read_csv(index_path, sep="\t")

        print(f"Indexed pairs: {len(df)}")
        print()

        dataset_success = 0
        dataset_failed = 0

        for i, row in enumerate(df.itertuples(index=False), start=1):

            try:

                input_10m = get_tiff_path(
                    dataset_root,
                    row.b2b3b4b8_10m,
                )

                input_05m = get_tiff_path(
                    dataset_root,
                    row.b2b3b4b8_05m,
                )

                if not input_10m.exists():
                    raise FileNotFoundError(
                        f"10m file not found: {input_10m}"
                    )

                if not input_05m.exists():
                    raise FileNotFoundError(
                        f"05m file not found: {input_05m}"
                    )

                output_name = (
                    input_05m.stem + "_resampled_10m.tif"
                )

                output_path = OUTPUT_ROOT / dataset / output_name

                if output_path.exists():
                    print(
                        f"[{i}/{len(df)}] SKIPPED — output already exists"
                    )
                    continue

                print(
                    f"[{i}/{len(df)}] "
                    f"{input_05m.name}"
                )

                resample_pair(
                    input_05m=input_05m,
                    reference_10m=input_10m,
                    output_path=output_path,
                )

                dataset_success += 1
                overall_success += 1

                print("  → SUCCESS")

            except Exception as e:

                dataset_failed += 1
                overall_failed += 1

                print(f"  → FAILED: {e}")

        print()
        print(f"{dataset} SUCCESS : {dataset_success}")
        print(f"{dataset} FAILED  : {dataset_failed}")
        print()

    print("=" * 70)
    print("PHASE 5 PREPROCESSING COMPLETE")
    print("=" * 70)
    print(f"Successful : {overall_success}")
    print(f"Failed     : {overall_failed}")
    print(f"Output     : {OUTPUT_ROOT}")
    print("=" * 70)


if __name__ == "__main__":
    main()