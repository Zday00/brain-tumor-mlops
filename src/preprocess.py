"""Prétraitement commun à l'entraînement, à l'API et au monitoring.

Le même code sert partout : l'image vue par le modèle en production est
préparée exactement comme pendant l'entraînement.
"""
import numpy as np
from PIL import Image

# Moyenne / écart-type ImageNet (attendus par MobileNetV2, utilisés aussi pour le CNN)
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def to_gray(img, size):
    """Image PIL -> tableau (size, size) en niveaux de gris, uint8."""
    img = img.convert("L").resize((size, size), Image.Resampling.BILINEAR)
    return np.asarray(img, dtype=np.uint8)


def image_stats(gray):
    """Luminosité (moyenne) et contraste (écart-type) d'une image en niveaux de gris."""
    return {"brightness": float(gray.mean()), "contrast": float(gray.std())}


def to_model_input(gray_batch):
    """(N, H, W) uint8 -> (N, 3, H, W) float32 normalisé, prêt pour le modèle."""
    x = gray_batch.astype(np.float32) / 255.0
    x = np.repeat(x[:, None, :, :], 3, axis=1)
    return ((x - MEAN[None, :, None, None]) / STD[None, :, None, None]).astype(np.float32)


def softmax(logits):
    z = logits - logits.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)
