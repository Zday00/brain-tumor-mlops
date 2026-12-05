import json

import numpy as np
import pytest

from src.config import CLASSES, MODEL_NAMES, ROOT, load_params
from src.select_model import passes_gate

REGISTRY = ROOT / "models" / "registry.json"
pytestmark = pytest.mark.skipif(not REGISTRY.exists(), reason="lancer d'abord dvc repro / dvc pull")


def load_metrics(name):
    return json.loads((ROOT / "reports" / f"metrics_{name}.json").read_text(encoding="utf-8"))


def test_le_champion_respecte_la_porte_de_qualite():
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    gate = load_params()["quality_gate"]
    assert passes_gate(load_metrics(registry["champion"]), gate)


@pytest.mark.parametrize("name", MODEL_NAMES)
def test_metriques_entre_0_et_1(name):
    m = load_metrics(name)
    for key in ("accuracy", "macro_f1", "tumor_recall", "mean_confidence"):
        assert 0 <= m[key] <= 1


@pytest.mark.parametrize("name", MODEL_NAMES)
def test_modele_onnx_sort_4_classes(name):
    from src.evaluate import load_session, predict_proba
    size = load_params()["data"]["img_size"]
    proba = predict_proba(load_session(ROOT / "models" / f"{name}.onnx"),
                          np.zeros((2, size, size), dtype=np.uint8))
    assert proba.shape == (2, len(CLASSES))
    assert np.allclose(proba.sum(axis=1), 1, atol=1e-4)
