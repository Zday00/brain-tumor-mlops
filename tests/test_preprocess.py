import numpy as np
from PIL import Image

from src.preprocess import image_stats, softmax, to_gray, to_model_input


def test_to_gray_redimensionne():
    img = Image.new("RGB", (300, 200), color=(100, 100, 100))
    gray = to_gray(img, 128)
    assert gray.shape == (128, 128) and gray.dtype == np.uint8


def test_entree_modele_au_bon_format():
    x = to_model_input(np.zeros((4, 128, 128), dtype=np.uint8))
    assert x.shape == (4, 3, 128, 128) and x.dtype == np.float32


def test_statistiques_image():
    stats = image_stats(np.full((10, 10), 50, dtype=np.uint8))
    assert stats == {"brightness": 50.0, "contrast": 0.0}


def test_softmax_somme_a_un():
    p = softmax(np.array([[1.0, 2.0, 3.0, 4.0]]))
    assert np.isclose(p.sum(), 1.0)
