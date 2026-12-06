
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

OUTPUT_FILE = OUTPUT_DIR / "bicubic_vs_cnn.json"

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ============================================================
# Metrics
# ============================================================

def calculate_metrics(prediction, target):

    difference = prediction - target

    mae = float(np.abs(difference).mean())

    rmse = float(
        math.sqrt(np.square(difference).mean())
    )

    data_range = float(
        target.max() - target.min()
    )

    if data_range == 0:
        data_range = 1.0

    if rmse == 0:
        psnr = float("inf")
    else:
        psnr = float(
            20 * math.log10(data_range / rmse)
        )

    band_ssim = calculate_ssim(
        prediction,
        target,
    )

    ssim = float(np.mean(band_ssim))

    return {
        "mae": mae,
        "rmse": rmse,
        "psnr": psnr,
        "ssim": ssim,
        "per_band_ssim": {
            "B": float(band_ssim[0]),
            "G": float(band_ssim[1]),
            "R": float(band_ssim[2]),
            "NIR": float(band_ssim[3]),
        },
    }


# ============================================================
# Main
# ============================================================

def main():

    print("=" * 65)
    print("BICUBIC VS CNN SUPER-RESOLUTION COMPARISON")
    print("=" * 65)

    print("Device:", DEVICE)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Load trained model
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

    # Find test images
    lr_files = sorted(
        TEST_LR_DIR.rglob("*.tif")
    )

    if not lr_files:
        raise RuntimeError("No test LR images found.")

    # Group samples by dataset
    dataset_groups = {}

    for path in lr_files:
        dataset_groups.setdefault(
            path.parent.name,
            [],
        ).append(path)

    results = {}

    # Process one representative sample per dataset
    for dataset_name, files in sorted(dataset_groups.items()):

        lr_path = files[len(files) // 2]

        hr_path = (
            TEST_HR_DIR
            / lr_path.relative_to(TEST_LR_DIR)
        )

        if not hr_path.exists():
            raise FileNotFoundError(hr_path)

        print("\nDataset:", dataset_name)
        print("Sample:", lr_path.name)

        # Load normalized LR and HR images
        with rasterio.open(lr_path) as src:
            lr_array = src.read().astype(np.float32)

        with rasterio.open(hr_path) as src:
            hr_array = src.read().astype(np.float32)

        lr_tensor = (
            torch.from_numpy(lr_array)
            .unsqueeze(0)
            .to(DEVICE)
        )

        # CNN prediction and bicubic baseline
        with torch.inference_mode():

            cnn_prediction = model(lr_tensor)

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

        results[dataset_name] = {
            "sample": lr_path.name,
            "cnn": cnn_metrics,
            "bicubic": bicubic_metrics,
        }

        print("\nCNN:")
        for metric, value in cnn_metrics.items():
            if isinstance(value, dict):
                continue
            print(f"  {metric.upper():6s}: {value:.6f}")

        print("\nBicubic:")
        for metric, value in bicubic_metrics.items():
            if isinstance(value, dict):
                continue
            print(f"  {metric.upper():6s}: {value:.6f}")

    # Save results
    output = {
        "checkpoint_epoch": int(checkpoint["epoch"]),
        "test_samples_compared": len(results),
        "metrics_space": "normalized",
        "comparison": results,
    }

    with open(OUTPUT_FILE, "w") as file:
        json.dump(
            output,
            file,
            indent=4,
            allow_nan=False,
        )

    # Summary
    print("\n" + "=" * 65)
    print("COMPARISON SUMMARY")
    print("=" * 65)

    for dataset_name, result in results.items():

        cnn = result["cnn"]
        bicubic = result["bicubic"]

        print(f"\n{dataset_name}")

        print(
            f"  MAE improvement : "
            f"{bicubic['mae'] - cnn['mae']:+.6f}"
        )

        print(
            f"  RMSE improvement: "
            f"{bicubic['rmse'] - cnn['rmse']:+.6f}"
        )

        print(
            f"  PSNR improvement: "
            f"{cnn['psnr'] - bicubic['psnr']:+.4f} dB"
        )

        print(
            f"  SSIM improvement: "
            f"{cnn['ssim'] - bicubic['ssim']:+.6f}"
        )

    print("\nResults saved to:")
    print(OUTPUT_FILE)

    print("\nCOMPARISON COMPLETE")


if __name__ == "__main__":
    main()
