"""Chemins, classes et lecture de params.yaml."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CLASSES = ["glioma", "meningioma", "notumor", "pituitary"]
NO_TUMOR = "notumor"
IMG_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MODEL_NAMES = ["cnn", "mobilenet"]


def load_params(path=ROOT / "params.yaml"):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def list_images(folder):
    """Toutes les images (jpg, jpeg, png) d'un dossier et de ses sous-dossiers, triées."""
    folder = Path(folder)
    if not folder.exists():
        return []
    return sorted(p for p in folder.rglob("*") if p.suffix.lower() in IMG_EXTENSIONS)
