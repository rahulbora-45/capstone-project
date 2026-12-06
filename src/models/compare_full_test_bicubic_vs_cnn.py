
import json
import math
from pathlib import Path

import numpy as np
import rasterio
import torch
import torch.nn.functional as F

from src.models.super_resolution_cnn import SuperResolutionCNN
from src.models.evaluate_super_resolution import calculate_ssim


# ============================================================
# Configuration
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

TEST_LR_DIR = PROJECT_ROOT / "data/prepared/test/lr"
TEST_HR_DIR = PROJECT_ROOT / "data/prepared/test/hr"

MODEL_PATH = (
    PROJECT_ROOT
    / "results/model_training/final/models/best_model.pth"
)

OUTPUT_DIR = PROJECT_ROOT / "results/model_evaluation"

OUTPUT_FILE = (
    OUTPUT_DIR / "full_test_bicubic_vs_cnn.json"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

BANDS = ["B", "G", "R", "NIR"]


# ============================================================
# Metrics
# ============================================================

def calculate_metrics(prediction, target):

    difference = prediction - target

    absolute_error = np.abs(difference)
    squared_error = np.square(difference)

    mae = float(absolute_error.mean())

    rmse = float(
        math.sqrt(squared_error.mean())
    )

    data_range = float(
        target.max() - target.min()
    )

    if data_range == 0:
        data_range = 1.0

    psnr = (
        float(20 * math.log10(data_range / rmse))
        if rmse > 0
        else None
    )

    band_ssim = calculate_ssim(
        prediction,
        target,
    )

    band_mae = absolute_error.mean(axis=(1, 2))
    band_rmse = np.sqrt(
        squared_error.mean(axis=(1, 2))
    )

    return {
        "mae": mae,
        "rmse": rmse,
        "psnr": psnr,
        "ssim": float(np.mean(band_ssim)),

        "per_band_mae": {
            BANDS[i]: float(band_mae[i])
            for i in range(4)
        },

        "per_band_rmse": {
            BANDS[i]: float(band_rmse[i])
            for i in range(4)
        },

        "per_band_ssim": {
            BANDS[i]: float(band_ssim[i])
            for i in range(4)
        },
    }


# ============================================================
# Metric accumulation
# ============================================================

def create_accumulator():

    return {
        "mae": [],
        "rmse": [],
        "psnr": [],
        "ssim": [],

        "per_band_mae": {
            band: [] for band in BANDS
        },

        "per_band_rmse": {
            band: [] for band in BANDS
        },

        "per_band_ssim": {
            band: [] for band in BANDS
        },
    }


def add_metrics(accumulator, metrics):

    for key in ["mae", "rmse", "psnr", "ssim"]:

        value = metrics[key]

        if value is not None:
            accumulator[key].append(value)

    for metric in [
        "per_band_mae",
        "per_band_rmse",
        "per_band_ssim",
    ]:

        for band in BANDS:

            accumulator[metric][band].append(
                metrics[metric][band]
            )


def summarize(accumulator):

    summary = {}

    for key in ["mae", "rmse", "psnr", "ssim"]:

        values = accumulator[key]

        summary[key] = (
            float(np.mean(values))
            if values else None
        )

    for metric in [
        "per_band_mae",
        "per_band_rmse",
        "per_band_ssim",
    ]:

        summary[metric] = {
            band: float(
                np.mean(accumulator[metric][band])
            )
            for band in BANDS
        }

    return summary


# ============================================================
# Improvement calculations
# ============================================================

def calculate_improvement(cnn, bicubic):

    improvement = {}

    for metric in ["mae", "rmse"]:

        reduction = (
            bicubic[metric] - cnn[metric]
        )

        improvement[metric] = {
            "absolute_reduction": reduction,
            "reduction_percent": (
                reduction / bicubic[metric] * 100
                if bicubic[metric] != 0
                else None
            ),
        }

    for metric in ["psnr", "ssim"]:

        improvement[metric] = {
            "absolute_improvement": (
                cnn[metric] - bicubic[metric]
                if cnn[metric] is not None
                and bicubic[metric] is not None
                else None
            )
        }

    for metric in [
        "per_band_mae",
        "per_band_rmse",
    ]:

        improvement[metric] = {}

        for band in BANDS:

            reduction = (
                bicubic[metric][band]
                - cnn[metric][band]
            )

            baseline = bicubic[metric][band]

            improvement[metric][band] = {
                "absolute_reduction": reduction,
                "reduction_percent": (
                    reduction / baseline * 100
                    if baseline != 0
                    else None
                ),
            }

    improvement["per_band_ssim"] = {
        band: {
            "absolute_improvement": (
                cnn["per_band_ssim"][band]
                - bicubic["per_band_ssim"][band]
            )
        }
        for band in BANDS
    }

    return improvement


# ============================================================
# Main
# ============================================================

def main():

    print("=" * 70)
    print("FULL TEST: BICUBIC VS CNN")
    print("=" * 70)

    print("Device:", DEVICE)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # Load model
    # --------------------------------------------------------

    if not MODEL_PATH.exists():
        raise FileNotFoundError(MODEL_PATH)

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
    )

    model = SuperResolutionCNN().to(DEVICE)

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model.eval()

    print("Checkpoint epoch:", checkpoint["epoch"])

    # --------------------------------------------------------
    # Find and validate test files
    # --------------------------------------------------------

    lr_files = sorted(
        TEST_LR_DIR.rglob("*.tif")
    )

    if not lr_files:
        raise RuntimeError(
            f"No LR images found: {TEST_LR_DIR}"
        )

    for lr_path in lr_files:

        hr_path = (
            TEST_HR_DIR
            / lr_path.relative_to(TEST_LR_DIR)
        )

        if not hr_path.exists():
            raise FileNotFoundError(
                f"Missing HR pair: {hr_path}"
            )

    print("Test images found:", len(lr_files))
    print("All HR pairs verified.")

    # --------------------------------------------------------
    # Accumulators
    # --------------------------------------------------------

    overall = {
        "cnn": create_accumulator(),
        "bicubic": create_accumulator(),
    }

    datasets = {}

    total_samples = len(lr_files)

    # --------------------------------------------------------
    # Evaluation
    # --------------------------------------------------------

    with torch.inference_mode():

        for index, lr_path in enumerate(
            lr_files,
            start=1,
        ):

            relative_path = lr_path.relative_to(
                TEST_LR_DIR
            )

            hr_path = (
                TEST_HR_DIR / relative_path
            )

            dataset_name = relative_path.parts[0]

            if dataset_name not in datasets:

                datasets[dataset_name] = {
                    "sample_count": 0,
                    "cnn": create_accumulator(),
                    "bicubic": create_accumulator(),
                }

            # Load images
            with rasterio.open(lr_path) as src:
                lr_array = src.read().astype(
                    np.float32
                )

            with rasterio.open(hr_path) as src:
                hr_array = src.read().astype(
                    np.float32
                )

            if (
                lr_array.shape[0] != 4
                or hr_array.shape[0] != 4
            ):
                raise RuntimeError(
                    f"Expected four bands: {relative_path}"
                )

            if (
                hr_array.shape[-2]
                != lr_array.shape[-2] * 2
                or hr_array.shape[-1]
                != lr_array.shape[-1] * 2
            ):
                raise RuntimeError(
                    f"Unexpected 2x dimensions: {relative_path}"
                )

            lr_tensor = (
                torch.from_numpy(lr_array)
                .unsqueeze(0)
                .to(DEVICE)
            )

            # CNN prediction
            cnn_prediction = model(lr_tensor)

            # Bicubic prediction
            bicubic_prediction = F.interpolate(
                lr_tensor,
                size=hr_array.shape[-2:],
                mode="bicubic",
                align_corners=False,
            )

            cnn_array = (
                cnn_prediction.squeeze(0)
                .cpu()
                .numpy()
            )

            bicubic_array = (
                bicubic_prediction.squeeze(0)
                .cpu()
                .numpy()
            )

            # Calculate metrics
            cnn_metrics = calculate_metrics(
                cnn_array,
                hr_array,
            )

            bicubic_metrics = calculate_metrics(
                bicubic_array,
                hr_array,
            )

            # Overall accumulation
            add_metrics(
                overall["cnn"],
                cnn_metrics,
            )

            add_metrics(
                overall["bicubic"],
                bicubic_metrics,
            )

            # Dataset accumulation
            dataset = datasets[dataset_name]

            dataset["sample_count"] += 1

            add_metrics(
                dataset["cnn"],
                cnn_metrics,
            )

            add_metrics(
                dataset["bicubic"],
                bicubic_metrics,
            )

            # Progress
            if (
                index % 100 == 0
                or index == total_samples
            ):

                print(
                    f"Processed {index}/{total_samples}"
                    f" | Dataset: {dataset_name}"
                )

    # --------------------------------------------------------
    # Final summaries
    # --------------------------------------------------------

    overall_cnn = summarize(overall["cnn"])
    overall_bicubic = summarize(overall["bicubic"])

    dataset_results = {}

    for dataset_name, values in sorted(
        datasets.items()
    ):

        cnn_summary = summarize(values["cnn"])
        bicubic_summary = summarize(values["bicubic"])

        dataset_results[dataset_name] = {
            "sample_count": values["sample_count"],
            "cnn": cnn_summary,
            "bicubic": bicubic_summary,
            "improvement": calculate_improvement(
                cnn_summary,
                bicubic_summary,
            ),
        }

    # --------------------------------------------------------
    # Save JSON
    # --------------------------------------------------------

    results = {
        "checkpoint_epoch": int(checkpoint["epoch"]),

        "test_samples": total_samples,

        "metrics_space": "normalized",

        "aggregation": (
            "Arithmetic mean of per-image metrics. "
            "Per-band metrics are also averaged per image."
        ),

        "bicubic_configuration": {
            "mode": "bicubic",
            "align_corners": False,
            "scale_factor": 2,
        },

        "overall": {
            "cnn": overall_cnn,
            "bicubic": overall_bicubic,
            "improvement": calculate_improvement(
                overall_cnn,
                overall_bicubic,
            ),
        },

        "datasets": dataset_results,
    }

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            allow_nan=False,
        )

    # --------------------------------------------------------
    # Final report
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("FULL TEST COMPARISON COMPLETE")
    print("=" * 70)

    print("Total samples:", total_samples)

    print("\nOVERALL RESULTS")

    for method, summary in [
        ("CNN", overall_cnn),
        ("Bicubic", overall_bicubic),
    ]:

        print(f"\n{method}")

        for metric in [
            "mae",
            "rmse",
            "psnr",
            "ssim",
        ]:

            print(
                f"  {metric.upper():6s}: "
                f"{summary[metric]:.6f}"
            )

    print("\nOVERALL IMPROVEMENT")

    improvement = results["overall"]["improvement"]

    for metric in ["mae", "rmse"]:

        print(
            f"  {metric.upper()} reduction: "
            f"{improvement[metric]['reduction_percent']:.2f}%"
        )

    for metric in ["psnr", "ssim"]:

        print(
            f"  {metric.upper()} improvement: "
            f"{improvement[metric]['absolute_improvement']:.6f}"
        )

    print("\nDATASET-WISE SUMMARY")

    for name, values in dataset_results.items():

        print(f"\n{name} ({values['sample_count']} samples)")

        for metric in ["mae", "rmse", "psnr", "ssim"]:

            cnn_value = values["cnn"][metric]
            bicubic_value = values["bicubic"][metric]

            print(
                f"  {metric.upper():6s} | "
                f"CNN: {cnn_value:.6f} | "
                f"Bicubic: {bicubic_value:.6f}"
            )

    print("\nResults saved to:")
    print(OUTPUT_FILE)

    print("\nCOMPARISON COMPLETE")


if __name__ == "__main__":
    main()
