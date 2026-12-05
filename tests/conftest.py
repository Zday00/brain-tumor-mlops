import io

import numpy as np
import pytest
from PIL import Image

from src.config import CLASSES

RULES = {"min_images_per_class": 2, "min_width": 64, "min_height": 64}


def save_image(path, size=96, seed=0):
    rng = np.random.default_rng(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rng.integers(0, 255, (size, size), dtype=np.uint8)).save(path)


@pytest.fixture
def fake_raw(tmp_path):
    """Petit jeu d'images factices avec la même structure que le jeu Kaggle."""
    seed = 0
    for split, n in (("Training", 3), ("Testing", 1)):
        for cls in CLASSES:
            for i in range(n):
                seed += 1
                save_image(tmp_path / split / cls / f"{cls}_{i}.png", seed=seed)
    return tmp_path


@pytest.fixture
def png_bytes():
    buffer = io.BytesIO()
    Image.fromarray(np.full((128, 128), 120, dtype=np.uint8)).save(buffer, format="PNG")
    buffer.seek(0)
    return buffer
