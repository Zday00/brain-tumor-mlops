"""Détection de dérive.

    python -m src.monitor data/new/production   # un dossier d'images (sous-dossiers = classes)
    python -m src.monitor logs/predictions.csv  # le journal de l'API
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from src.config import CLASSES, ROOT, list_images, load_params
from src.predict import Predictor
from src.preprocess import image_stats


def from_folder(folder):
    predictor = Predictor()
    rows, labels = [], []
    for path in list_images(folder):
        with Image.open(path) as img:
            gray = predictor.prepare(img)
        champ, chall = predictor.predict(gray, "champion"), predictor.predict(gray, "challenger")
        s = image_stats(gray)
        rows.append({"brightness": s["brightness"], "contrast": s["contrast"],
                     "conf": champ["confiance"], "pred": champ["classe"],
                     "accord": champ["classe"] == chall["classe"]})
        labels.append(path.parent.name if path.parent.name in CLASSES else None)
    return rows, labels


def from_log(csv_path):
    with open(csv_path, encoding="utf-8") as f:
        rows = [{"brightness": float(r["luminosite"]), "contrast": float(r["contraste"]),
                 "conf": float(r["confiance_champion"]), "pred": r["classe_champion"],
                 "accord": r["accord"] == "1"} for r in csv.DictReader(f)]
    return rows, [None] * len(rows)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    source = Path(sys.argv[1])
    cfg = load_params()["monitoring"]
    ref = json.loads((ROOT / "reports" / "reference_stats.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "models" / "registry.json").read_text(encoding="utf-8"))
    champ_metrics = json.loads(
        (ROOT / "reports" / f"metrics_{registry['champion']}.json").read_text(encoding="utf-8"))

    rows, labels = from_folder(source) if source.is_dir() else from_log(source)
    if not rows:
        print("Aucune donnée à analyser.")
        sys.exit(1)

    alerts, report = [], {"source": str(source), "n": len(rows), "variables": {}}
    print(f"Référence : {ref['n']} images | Production : {len(rows)} images")
    print(f"{'variable':12s} {'moy. ref':>9s} {'moy. prod':>9s} {'écart (σ)':>9s}  statut")
    for key in ("brightness", "contrast"):
        prod_mean = float(np.mean([r[key] for r in rows]))
        shift = abs(prod_mean - ref[key]["mean"]) / max(ref[key]["std"], 1e-6)
        status = "DÉRIVE" if shift > cfg["drift_threshold"] else "ok"
        if status == "DÉRIVE":
            alerts.append(f"dérive sur {key}")
        report["variables"][key] = {"ref": ref[key]["mean"], "prod": prod_mean, "ecart_sigma": shift}
        print(f"{key:12s} {ref[key]['mean']:9.2f} {prod_mean:9.2f} {shift:9.2f}  {status}")

    conf = float(np.mean([r["conf"] for r in rows]))
    conf_ref = champ_metrics["mean_confidence"]
    disagreement = 1 - float(np.mean([r["accord"] for r in rows]))
    print(f"Confiance moyenne du champion : {conf_ref:.3f} (test) -> {conf:.3f} (production)")
    print(f"Désaccord champion / challenger : {disagreement:.1%} (seuil {cfg['max_disagreement']:.0%})")
    if conf_ref - conf > cfg["min_confidence_drop"]:
        alerts.append("baisse de confiance du champion")
    if disagreement > cfg["max_disagreement"]:
        alerts.append("désaccord élevé entre les deux modèles")
    report.update({"confiance": conf, "confiance_ref": conf_ref, "desaccord": disagreement})

    if all(labels):   # étiquettes connues : on mesure directement la performance
        y = np.array([CLASSES.index(lbl) for lbl in labels])
        pred = np.array([CLASSES.index(r["pred"]) for r in rows])
        nt = CLASSES.index("notumor")
        tumor_recall = float(((y != nt) & (pred != nt)).sum() / max((y != nt).sum(), 1))
        acc = float((y == pred).mean())
        print(f"Performance réelle du champion : accuracy {champ_metrics['accuracy']:.3f} -> {acc:.3f}"
              f" | tumor_recall {champ_metrics['tumor_recall']:.3f} -> {tumor_recall:.3f}")
        report.update({"accuracy": acc, "tumor_recall": tumor_recall})

    report["alertes"] = alerts
    (ROOT / "reports" / "monitoring.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    if alerts:
        print(f"ALERTE : {', '.join(alerts)} -> réentraîner les modèles.")
    else:
        print("Aucune dérive détectée.")


if __name__ == "__main__":
    main()
