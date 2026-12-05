"""Chargement des deux modèles ONNX et prédiction sur une image."""
import json

import onnxruntime as ort

from src.config import CLASSES, NO_TUMOR, ROOT
from src.preprocess import softmax, to_gray, to_model_input


class Predictor:
    def __init__(self, models_dir=ROOT / "models"):
        self.registry = json.loads((models_dir / "registry.json").read_text(encoding="utf-8"))
        self.img_size = self.registry["img_size"]
        self.sessions = {}
        for role in ("champion", "challenger"):
            path = models_dir / f"{self.registry[role]}.onnx"
            self.sessions[role] = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])

    def prepare(self, pil_image):
        return to_gray(pil_image, self.img_size)

    def predict(self, gray, role="champion"):
        session = self.sessions[role]
        logits = session.run(None, {session.get_inputs()[0].name: to_model_input(gray[None])})[0]
        proba = softmax(logits)[0]
        k = int(proba.argmax())
        return {
            "modele": self.registry[role],
            "role": role,
            "classe": CLASSES[k],
            "tumeur": CLASSES[k] != NO_TUMOR,
            "confiance": round(float(proba[k]), 4),
            "probabilites": {c: round(float(p), 4) for c, p in zip(CLASSES, proba)},
        }
