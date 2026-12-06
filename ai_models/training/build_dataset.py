
from pathlib import Path
from collections import Counter
import random

from PIL import Image

# ---------------- CONFIGURATION ----------------

RAW = Path("ai_models/datasets/raw")
OUT = Path("ai_models/datasets/processed")

MAX_SIDE = 512
SEED = 42

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15

EXTS = {".jpg", ".jpeg", ".png"}

random.seed(SEED)

# ---------------- LABEL MAPPING ----------------

EXTRA = {
    # Rice
    "Bacterial Leaf Blight": "Rice___Bacterial_leaf_blight",
    "Brown Spot": "Rice___Brown_spot",
    "Healthy Rice Leaf": "Rice___Healthy",
    "Leaf Blast": "Rice___Leaf_blast",
    "Leaf scald": "Rice___Leaf_scald",
    "Sheath Blight": "Rice___Sheath_blight",

    # Groundnut
    "early_leaf_spot": "Groundnut___Early_leaf_spot",
    "healthy leaf": "Groundnut___Healthy",
    "late leaf spot": "Groundnut___Late_leaf_spot",
    "nutrition deficiency": "Groundnut___Nutrition_deficiency",
    "rust": "Groundnut___Rust",
}

PLANT_PREFIXES = (
    "Tomato",
    "Potato",
    "Pepper,_bell",
)

# ---------------- IMAGE SAVING ----------------

def save(src: Path, dst: Path) -> bool:
    try:
        with Image.open(src) as im:
            im = im.convert("RGB")
            im.thumbnail((MAX_SIDE, MAX_SIDE))

            dst.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            im.save(dst, "JPEG", quality=90)

        return True

    except Exception as e:
        print(f"Skipped {src.name}: {e}")
        return False


# ---------------- FIND CLASSES ----------------

def find_classes():

    classes = {}

    # Rice
    rice_root = RAW / "rice"

    for class_name, label in EXTRA.items():

        if class_name in {
            "Bacterial Leaf Blight",
            "Brown Spot",
            "Healthy Rice Leaf",
            "Leaf Blast",
            "Leaf scald",
            "Sheath Blight",
        }:

            folder = rice_root / "Rice_Leaf_AUG" / class_name

            if folder.exists():
                classes[label] = (folder, True)

    # Groundnut
    groundnut_root = RAW / "groundnut"

    for class_name, label in EXTRA.items():

        if class_name in {
            "early_leaf_spot",
            "healthy leaf",
            "late leaf spot",
            "nutrition deficiency",
            "rust",
        }:

            matches = list(groundnut_root.rglob(class_name))

            if matches:
                classes[label] = (matches[0], False)

    # PlantVillage
    plant_root = RAW / "plantvillage dataset" / "color"

    for folder in plant_root.iterdir():

        if not folder.is_dir():
            continue

        if not folder.name.startswith(PLANT_PREFIXES):
            continue

        name = folder.name

        parts = name.split("___", 1)

        if len(parts) != 2:
            continue

        plant, disease = parts

        plant = plant.replace("Pepper,_bell", "Pepper")

        disease = disease.strip("_")

        label = f"{plant}___{disease}"

        classes[label] = (folder, False)

    return classes


# ---------------- BUILD DATASET ----------------

def main():

    classes = find_classes()

    print("\nSelected classes:", len(classes))

    OUT.mkdir(parents=True, exist_ok=True)

    summary = {}

    for lab, (folder, exclude_aug) in sorted(classes.items()):

        print(f"\nProcessing: {lab}")

        files = []

        for f in folder.rglob("*"):

            if not f.is_file():
                continue

            if f.suffix.lower() not in EXTS:
                continue

            if exclude_aug and (
                "aug" in f.name.lower()
                or "augmented" in f.name.lower()
            ):
                continue

            files.append(f)

        random.shuffle(files)

        n = len(files)

        train_end = int(n * TRAIN_RATIO)
        val_end = train_end + int(n * VAL_RATIO)

        parts = {
            "train": files[:train_end],
            "val": files[train_end:val_end],
            "test": files[val_end:],
        }

        saved_counts = Counter()

        for split, fs in parts.items():

            k = 0

            for f in fs:

                destination = (
                    OUT / split / lab / f"{k:05d}.jpg"
                )

                if save(f, destination):
                    k += 1
                    saved_counts[split] += 1

        total = sum(saved_counts.values())

        summary[lab] = total

        print(
            f"Train: {saved_counts['train']} | "
            f"Val: {saved_counts['val']} | "
            f"Test: {saved_counts['test']} | "
            f"Total: {total}"
        )

    # ---------------- FINAL SUMMARY ----------------

    print("\n========== DATASET SUMMARY ==========")

    for lab, count in sorted(summary.items()):
        print(f"{lab:45s} {count:6d}")

    print("\nTotal classes:", len(summary))
    print("Total saved images:", sum(summary.values()))

    print("\nDataset created at:", OUT.resolve())


if __name__ == "__main__":
    main()
