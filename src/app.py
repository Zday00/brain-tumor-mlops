"""API Flask + page web. Chaque image passe par les DEUX modèles (mode « shadow »)."""
import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from PIL import Image

from src.config import ROOT
from src.predict import Predictor
from src.preprocess import image_stats

ALLOWED = {".jpg", ".jpeg", ".png"}
LOG_FILE = ROOT / "logs" / "predictions.csv"
LOG_FIELDS = ["horodatage", "fichier", "largeur", "hauteur", "luminosite", "contraste",
              "champion", "classe_champion", "confiance_champion",
              "challenger", "classe_challenger", "confiance_challenger", "accord"]

app = Flask(__name__, template_folder=str(ROOT / "templates"))
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # 5 Mo maximum
COUNTERS = Counter()
_predictor = None


def get_predictor():
    global _predictor
    if _predictor is None:
        _predictor = Predictor()
    return _predictor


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


def run_both(img, filename):
    predictor = get_predictor()
    gray = predictor.prepare(img)
    champ = predictor.predict(gray, "champion")
    chall = predictor.predict(gray, "challenger")
    agree = champ["classe"] == chall["classe"]

    COUNTERS["total"] += 1
    COUNTERS[champ["classe"]] += 1
    COUNTERS["desaccords"] += 0 if agree else 1

    stats = image_stats(gray)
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
    return champ, chall, agree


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
    champ, chall, _ = run_both(img, request.files["image"].filename)
    return jsonify(champ if role == "champion" else chall)


@app.post("/compare")
def compare():
    img, err = read_image()
    if err:
        return error(err)
    champ, chall, agree = run_both(img, request.files["image"].filename)
    return jsonify({"champion": champ, "challenger": chall, "accord": agree})


@app.get("/metrics")
def metrics():
    total = COUNTERS["total"]
    data = dict(COUNTERS)
    data["taux_desaccord"] = round(COUNTERS["desaccords"] / total, 3) if total else 0.0
    return jsonify(data)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
