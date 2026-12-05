"""Simule un lot de production venant d'un « nouvel appareil IRM ».

On prend les images de la réserve (pool, jamais vues à l'entraînement) et on les
assombrit, les floute et ajoute du bruit. Les étiquettes sont conservées.
"""
import csv
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

from src.config import ROOT, load_params

OUT_DIR = ROOT / "data" / "new" / "production"


def degrade(img, drift, rng):
    img = img.convert("L")
    img = ImageEnhance.Brightness(img).enhance(drift["brightness"])
    img = img.filter(ImageFilter.GaussianBlur(drift["blur_radius"]))
    arr = np.asarray(img, dtype=np.float32)
    arr = arr + rng.normal(0, drift["noise_std"], arr.shape)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def main():
    params = load_params()
    drift = params["drift"]
    rng = np.random.default_rng(params["data"]["random_state"])

    shutil.rmtree(OUT_DIR, ignore_errors=True)
    with open(ROOT / "data" / "splits" / "pool.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        target = OUT_DIR / row["label"] / (Path(row["path"]).stem + ".png")
        target.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(ROOT / row["path"]) as img:
            degrade(img, drift, rng).save(target)
    print(f"{len(rows)} images de production écrites dans {OUT_DIR.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
