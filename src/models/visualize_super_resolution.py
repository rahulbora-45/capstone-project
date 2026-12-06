
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import rasterio
import torch
import torch.nn.functional as F

from src.models.super_resolution_cnn import SuperResolutionCNN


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

NORMALIZATION_FILE = (
    PROJECT_ROOT
    / "data/prepared/normalization/training_statistics.json"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "results/model_evaluation/visualizations"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ============================================================
# Display helpers
# ============================================================

def stretch_band(band, reference):
    """Use HR percentiles for consistent display scaling."""

    low, high = np.percentile(reference, [2, 98])

    if high <= low:
        high = low + 1.0

    return np.clip(
        (band - low) / (high - low),
        0,
        1,
    )


def make_rgb(array, reference):
    """
    Input band order: B, G, R, NIR.
    Display order: R, G, B.
    """

    red = stretch_band(array[2], reference[2])
    green = stretch_band(array[1], reference[1])
    blue = stretch_band(array[0], reference[0])

    return np.stack(
        [red, green, blue],
        axis=-1,
    )


# ============================================================
# Main
# ============================================================

def main():

    print("=" * 65)
    print("MULTISPECTRAL SUPER-RESOLUTION VISUALIZATION")
    print("=" * 65)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Load normalization statistics
    with open(NORMALIZATION_FILE, "r") as file:
        stats = json.load(file)

    mean = np.asarray(
        stats["mean"],
        dtype=np.float32,
    )

    std = np.asarray(
        stats["std"],
        dtype=np.float32,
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

    print("Device:", DEVICE)
    print("Checkpoint epoch:", checkpoint["epoch"])

    # Find test images
    lr_files = sorted(
        TEST_LR_DIR.rglob("*.tif")
    )

    if not lr_files:
        raise RuntimeError("No test LR images found.")

    # Select one representative image from each dataset
    dataset_groups = {}

    for path in lr_files:
        dataset_groups.setdefault(
            path.parent.name,
            [],
        ).append(path)

    print("Datasets found:", list(dataset_groups))

    for dataset_name, files in sorted(dataset_groups.items()):

        # Select middle sample deterministically
        lr_path = files[len(files) // 2]

        hr_path = (
            TEST_HR_DIR
            / lr_path.relative_to(TEST_LR_DIR)
        )

        if not hr_path.exists():
            raise FileNotFoundError(hr_path)

        print("\nProcessing:", dataset_name)
        print("Sample:", lr_path.name)

        # Load LR and HR arrays
        with rasterio.open(lr_path) as src:
            lr_array = src.read().astype(np.float32)

        with rasterio.open(hr_path) as src:
            hr_array = src.read().astype(np.float32)

        # Model inference
        lr_tensor = (
            torch.from_numpy(lr_array)
            .unsqueeze(0)
            .to(DEVICE)
        )

        with torch.inference_mode():
            prediction = model(lr_tensor)

            # Bicubic interpolation baseline
            bicubic = F.interpolate(
                lr_tensor,
                size=hr_array.shape[-2:],
                mode="bicubic",
                align_corners=False,
            )

        prediction_array = (
            prediction.squeeze(0).cpu().numpy()
        )

        bicubic_array = (
            bicubic.squeeze(0).cpu().numpy()
        )

        # Denormalize all images
        mean_view = mean[:, None, None]
        std_view = std[:, None, None]

        prediction_radiometric = (
            prediction_array * std_view + mean_view
        )

        bicubic_radiometric = (
            bicubic_array * std_view + mean_view
        )

        hr_radiometric = (
            hr_array * std_view + mean_view
        )

        # Build comparison figure
        fig, axes = plt.subplots(
            2,
            3,
            figsize=(15, 9),
        )

        images = [
            bicubic_radiometric,
            prediction_radiometric,
            hr_radiometric,
        ]

        titles = [
            "LR Input (Bicubic 2x)",
            "Predicted Super-Resolution",
            "Ground Truth HR",
        ]

        for column, (image, title) in enumerate(
            zip(images, titles)
        ):

            axes[0, column].imshow(
                make_rgb(image, hr_radiometric)
            )

            axes[0, column].set_title(
                title,
                fontsize=12,
            )

            axes[1, column].imshow(
                stretch_band(
                    image[3],
                    hr_radiometric[3],
                ),
                cmap="gray",
                vmin=0,
                vmax=1,
            )

            axes[1, column].set_title(
                "NIR - " + title,
                fontsize=11,
            )

            axes[0, column].axis("off")
            axes[1, column].axis("off")

        fig.suptitle(
            f"{dataset_name} - 2x Multispectral Super-Resolution",
            fontsize=15,
        )

        fig.tight_layout()

        output_path = (
            OUTPUT_DIR
            / f"{dataset_name}_comparison.png"
        )

        fig.savefig(
            output_path,
            dpi=180,
            bbox_inches="tight",
        )

        plt.close(fig)

        print("Saved:", output_path)

    print("\n" + "=" * 65)
    print("VISUALIZATION COMPLETE")
    print("Output directory:", OUTPUT_DIR)
    print("=" * 65)


if __name__ == "__main__":
    main()
