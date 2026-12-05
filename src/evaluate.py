"""Évalue les DEUX modèles ONNX sur le même jeu de test et écrit leurs métriques."""
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, recall_score

from src.config import CLASSES, MODEL_NAMES, NO_TUMOR, ROOT
from src.preprocess import softmax, to_model_input


def load_session(path):
    return ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])


def predict_proba(session, X, batch_size=64):
    input_name = session.get_inputs()[0].name
    out = [softmax(session.run(None, {input_name: to_model_input(X[i:i + batch_size])})[0])
           for i in range(0, len(X), batch_size)]
    return np.concatenate(out)


def compute_metrics(y, proba):
    pred = proba.argmax(1)
    nt = CLASSES.index(NO_TUMOR)
    tumor_true, tumor_pred = y != nt, pred != nt
    recalls = recall_score(y, pred, labels=range(len(CLASSES)), average=None, zero_division=0)
    return {
        "accuracy": round(float(accuracy_score(y, pred)), 4),
        "macro_f1": round(float(f1_score(y, pred, average="macro")), 4),
        "tumor_recall": round(float((tumor_true & tumor_pred).sum() / max(tumor_true.sum(), 1)), 4),
        "tumeurs_manquees": int((tumor_true & ~tumor_pred).sum()),
        "fausses_alertes": int((~tumor_true & tumor_pred).sum()),
        "recall_par_classe": {c: round(float(r), 4) for c, r in zip(CLASSES, recalls)},
        "mean_confidence": round(float(proba.max(1).mean()), 4),
        "n_test": int(len(y)),
        "confusion": confusion_matrix(y, pred, labels=range(len(CLASSES))).tolist(),
    }


def latency_ms(session, X, n=30):
    input_name = session.get_inputs()[0].name
    sample = X[:n]
    start = time.perf_counter()
    for img in sample:
        session.run(None, {input_name: to_model_input(img[None])})
    return round((time.perf_counter() - start) / max(len(sample), 1) * 1000, 2)


def main():
    data = ROOT / "data" / "processed"
    test = np.load(data / "test.npz")
    drift_path = data / "test_drift.npz"
    drift = np.load(drift_path) if drift_path.exists() else None

    print(f"{'modèle':10s} {'accuracy':>8s} {'macro_f1':>8s} {'tumor_recall':>12s} {'manquées':>8s} {'latence':>9s}")
    for name in MODEL_NAMES:
        path = ROOT / "models" / f"{name}.onnx"
        session = load_session(path)
        metrics = compute_metrics(test["y"], predict_proba(session, test["X"]))
        if drift is not None:
            m = compute_metrics(drift["y"], predict_proba(session, drift["X"]))
            metrics["drift"] = {k: m[k] for k in ("accuracy", "macro_f1", "tumor_recall", "n_test")}
        metrics["latence_ms"] = latency_ms(session, test["X"])
        metrics["taille_mo"] = round(Path(path).stat().st_size / 1e6, 2)
        metrics["model"] = name
        (ROOT / "reports" / f"metrics_{name}.json").write_text(
            json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"{name:10s} {metrics['accuracy']:8.3f} {metrics['macro_f1']:8.3f} "
              f"{metrics['tumor_recall']:12.3f} {metrics['tumeurs_manquees']:8d} {metrics['latence_ms']:7.1f}ms")
    print("Métriques sauvegardées : reports/metrics_cnn.json, reports/metrics_mobilenet.json")


if __name__ == "__main__":
    main()
