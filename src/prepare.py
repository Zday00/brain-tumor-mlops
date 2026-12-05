"""Redimensionne les images et les range dans des tableaux numpy (.npz).

Écrit aussi les statistiques de référence (luminosité, contraste) utilisées
par le monitoring pour détecter une dérive.
"""
import csv
import json

import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split

from src.config import CLASSES, ROOT, list_images, load_params
from src.preprocess import image_stats, to_gray

OUT_DIR = ROOT / "data" / "processed"


def read_split(name):
    with open(ROOT / "data" / "splits" / f"{name}.csv", encoding="utf-8") as f:
        return [(row["path"], row["label"]) for row in csv.DictReader(f)]


def to_arrays(items, size):
    X = np.zeros((len(items), size, size), dtype=np.uint8)
    for i, (path, _) in enumerate(items):
        with Image.open(ROOT / path) as img:
            X[i] = to_gray(img, size)
    y = np.array([CLASSES.index(label) for _, label in items], dtype=np.int64)
    return X, y


def main():
    d = load_params()["data"]
    size = d["img_size"]
    splits = {name: read_split(name) for name in ("train", "val", "test")}

    if d["include_production"]:
        prod = [(p.relative_to(ROOT).as_posix(), p.parent.name)
                for p in list_images(ROOT / "data" / "new" / "production")]
        prod_train, prod_test = train_test_split(
            prod, test_size=0.3, stratify=[label for _, label in prod],
            random_state=d["random_state"])
        splits["train"] = splits["train"] + prod_train
        splits["test_drift"] = prod_test
        print(f"Lot de production ajouté : {len(prod_train)} en train, {len(prod_test)} en test_drift")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.npz"):
        old.unlink()
    for name, items in splits.items():
        X, y = to_arrays(items, size)
        np.savez_compressed(OUT_DIR / f"{name}.npz", X=X, y=y)
        print(f"{name:10s}: {len(y)} images {X.shape[1]}x{X.shape[2]}")

    X_train = np.load(OUT_DIR / "train.npz")["X"]
    stats = [image_stats(img) for img in X_train]
    reference = {"n": len(stats), "img_size": size}
    for key in ("brightness", "contrast"):
        values = np.array([s[key] for s in stats])
        reference[key] = {"mean": float(values.mean()), "std": float(values.std())}
    out = ROOT / "reports" / "reference_stats.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(reference, indent=2), encoding="utf-8")
    print("Statistiques de référence : reports/reference_stats.json")


if __name__ == "__main__":
    main()
