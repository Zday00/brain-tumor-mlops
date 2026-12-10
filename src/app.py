"""API Flask + page web. Chaque image passe par les DEUX modèles (mode « shadow »)."""
import csv
import json
import os
import subprocess
import time
from collections import Counter
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_from_directory
from PIL import Image

from src.config import CLASSES, MODEL_NAMES, ROOT, list_images, load_params
from src.predict import Predictor
from src.preprocess import image_stats

ALLOWED = {".jpg", ".jpeg", ".png"}
LOG_FILE = ROOT / "logs" / "predictions.csv"
LOG_FIELDS = ["horodatage", "fichier", "largeur", "hauteur", "luminosite", "contraste",
              "champion", "classe_champion", "confiance_champion",
              "challenger", "classe_challenger", "confiance_challenger", "accord"]
EXAMPLES_DIR = ROOT / "examples" / "plateau"

app = Flask(__name__, template_folder=str(ROOT / "templates"))
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # 5 Mo maximum
COUNTERS = Counter()
_predictor = None


def get_predictor():
    global _predictor
    if _predictor is None:
        _predictor = Predictor()
    return _predictor


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


@lru_cache(maxsize=1)
def reference_stats():
    return read_json(ROOT / "reports" / "reference_stats.json")


@lru_cache(maxsize=1)
def app_version():
    """APP_VERSION (fixée au build de l'image Docker), sinon « git describe », sinon « dev »."""
    if os.environ.get("APP_VERSION"):
        return os.environ["APP_VERSION"]
    try:
        out = subprocess.run(["git", "describe", "--tags", "--always"], cwd=ROOT,
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip() or "dev"
    except (OSError, subprocess.SubprocessError):
        return "dev"


def read_image():
    """Renvoie (image PIL, None) ou (None, message d'erreur)."""
    f = request.files.get("image")
    if f is None or f.filename == "":
        return None, "aucun fichier reçu (champ 'image' attendu)"
    if Path(f.filename).suffix.lower() not in ALLOWED:
        return None, "format refusé : jpg, jpeg ou png uniquement"
    try:
        img = Image.open(f.stream)
        img.load()
    except Exception:
        return None, "fichier illisible : ce n'est pas une image valide"
    if img.width < 64 or img.height < 64:
        return None, "image trop petite (minimum 64x64)"
    return img, None


def describe_image(stats):
    """Luminosité et contraste de l'image, et leur écart à la référence d'entraînement (en σ)."""
    out = {"luminosite": round(stats["brightness"], 2), "contraste": round(stats["contrast"], 2)}
    ref = reference_stats()
    if ref is None:
        return out
    seuil = load_params()["monitoring"].get("image_threshold", 2.0)
    for key, name in (("brightness", "luminosite"), ("contrast", "contraste")):
        shift = abs(stats[key] - ref[key]["mean"]) / max(ref[key]["std"], 1e-6)
        out[f"ecart_{name}_sigma"] = round(shift, 2)
    out["seuil_sigma"] = seuil
    out["hors_distribution"] = max(out["ecart_luminosite_sigma"], out["ecart_contraste_sigma"]) > seuil
    return out


def run_both(img, filename, journal=True):
    """Les deux modèles sur la même image. journal=False : ni compteurs, ni journal CSV."""
    predictor = get_predictor()
    gray = predictor.prepare(img)
    results = []
    for role in ("champion", "challenger"):
        start = time.perf_counter()
        res = predictor.predict(gray, role)
        res["latence_ms"] = round((time.perf_counter() - start) * 1000, 2)
        results.append(res)
    champ, chall = results
    agree = champ["classe"] == chall["classe"]
    stats = image_stats(gray)
    if not journal:
        return champ, chall, agree, stats

    COUNTERS["total"] += 1
    COUNTERS[champ["classe"]] += 1
    COUNTERS["desaccords"] += 0 if agree else 1

    LOG_FILE.parent.mkdir(exist_ok=True)
    new_file = not LOG_FILE.exists()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({
            "horodatage": datetime.now().isoformat(timespec="seconds"), "fichier": filename,
            "largeur": img.width, "hauteur": img.height,
            "luminosite": round(stats["brightness"], 2), "contraste": round(stats["contrast"], 2),
            "champion": champ["modele"], "classe_champion": champ["classe"],
            "confiance_champion": champ["confiance"],
            "challenger": chall["modele"], "classe_challenger": chall["classe"],
            "confiance_challenger": chall["confiance"], "accord": int(agree)})
    return champ, chall, agree, stats


def error(message, code=400):
    COUNTERS["erreurs"] += 1
    return jsonify({"erreur": message}), code


@app.errorhandler(413)
def too_large(_):
    return error("fichier trop volumineux (maximum 5 Mo)", 413)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    reg = get_predictor().registry
    return jsonify({"status": "ok", "champion": reg["champion"], "challenger": reg["challenger"]})


@app.post("/predict")
def predict():
    role = request.args.get("model", "champion")
    if role not in ("champion", "challenger"):
        return error("model doit valoir 'champion' ou 'challenger'")
    img, err = read_image()
    if err:
        return error(err)
    champ, chall, _, _ = run_both(img, request.files["image"].filename)
    return jsonify(champ if role == "champion" else chall)


@app.post("/compare")
def compare():
    img, err = read_image()
    if err:
        return error(err)
    journal = request.args.get("journal", "1") != "0"
    champ, chall, agree, stats = run_both(img, request.files["image"].filename, journal)
    return jsonify({"champion": champ, "challenger": chall, "accord": agree,
                    "image": describe_image(stats), "journal": journal})


@app.get("/metrics")
def metrics():
    total = COUNTERS["total"]
    data = dict(COUNTERS)
    data["taux_desaccord"] = round(COUNTERS["desaccords"] / total, 3) if total else 0.0
    return jsonify(data)


@app.get("/info")
def info():
    """Tout ce que la notice du modèle affiche : registre, seuils, métriques, référence, version."""
    params = load_params()
    registry = get_predictor().registry
    keys = ("accuracy", "macro_f1", "tumor_recall", "tumeurs_manquees", "fausses_alertes",
            "latence_ms", "taille_mo", "recall_par_classe", "mean_confidence", "n_test")
    modeles = {}
    for name in MODEL_NAMES:
        metrics_file = read_json(ROOT / "reports" / f"metrics_{name}.json") or {}
        modele = {k: metrics_file[k] for k in keys if k in metrics_file}
        train = read_json(ROOT / "reports" / f"train_{name}.json")
        if train and "n_params" in train:
            modele["n_params"] = train["n_params"]
        modeles[name] = modele
    return jsonify({
        "version": app_version(),
        "classes": CLASSES,
        "registre": {k: registry.get(k) for k in
                     ("champion", "challenger", "critere", "scores", "challenger_passe_la_porte")},
        "porte_de_qualite": params["quality_gate"],
        "surveillance": params["monitoring"],
        "derive_simulee": params["drift"],
        "modeles": modeles,
        "reference": reference_stats(),
    })


def example_entry(path):
    stem = path.stem.lower()
    classe = next((c for c in CLASSES if c in stem), None)
    source = "nouvel_appareil" if stem.startswith("nouvel_appareil") else "test"
    return {"nom": path.name, "classe": classe, "source": source, "url": f"/exemples/{path.name}"}


@app.get("/exemples")
def exemples():
    """Plateau d'exemples : IRM du jeu de test (2 par classe) et du « nouvel appareil »."""
    entries = [example_entry(p) for p in list_images(EXAMPLES_DIR)]
    entries.sort(key=lambda e: (e["source"] != "test", CLASSES.index(e["classe"])
                                if e["classe"] in CLASSES else len(CLASSES), e["nom"]))
    return jsonify(entries)


@app.get("/exemples/<nom>")
def exemple(nom):
    if Path(nom).suffix.lower() not in ALLOWED:
        abort(404)
    return send_from_directory(EXAMPLES_DIR, nom, max_age=3600)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
