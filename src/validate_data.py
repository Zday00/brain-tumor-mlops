"""Contrôle qualité des images brutes avant tout entraînement."""
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

from src.config import CLASSES, ROOT, list_images, load_params


def validate(raw_dir, rules):
    """Renvoie (erreurs, avertissements, rapport). Une erreur bloque le pipeline."""
    raw_dir = Path(raw_dir)
    errors, warnings = [], []
    report = {"comptes": {}}
    hashes = {}

    for split in ("Training", "Testing"):
        split_dir = raw_dir / split
        if not split_dir.is_dir():
            errors.append(f"dossier manquant : {split}/")
            continue
        extra = sorted(d.name for d in split_dir.iterdir() if d.is_dir() and d.name not in CLASSES)
        if extra:
            errors.append(f"classes inconnues dans {split}/ : {extra}")

        counts = {}
        for cls in CLASSES:
            cls_dir = split_dir / cls
            if not cls_dir.is_dir():
                errors.append(f"classe manquante : {split}/{cls}/")
                continue
            images = list_images(cls_dir)
            counts[cls] = len(images)
            if split == "Training" and len(images) < rules["min_images_per_class"]:
                errors.append(f"{split}/{cls} : {len(images)} images (minimum {rules['min_images_per_class']})")
            for path in images:
                name = f"{split}/{cls}/{path.name}"
                try:
                    with Image.open(path) as im:
                        im.verify()           # détecte un fichier corrompu
                    with Image.open(path) as im:
                        width, height = im.size
                except Exception:
                    errors.append(f"image illisible : {name}")
                    continue
                if width < rules["min_width"] or height < rules["min_height"]:
                    errors.append(f"image trop petite ({width}x{height}) : {name}")
                digest = hashlib.md5(path.read_bytes()).hexdigest()
                hashes.setdefault(digest, []).append(name)
        report["comptes"][split] = counts

    duplicates = [names for names in hashes.values() if len(names) > 1]
    train_test = [n for n in duplicates if {x.split("/")[0] for x in n} == {"Training", "Testing"}]
    other_label = [n for n in duplicates if len({x.split("/")[1] for x in n}) > 1]
    report["doublons"] = len(duplicates)
    report["doublons_train_test"] = len(train_test)
    report["doublons_etiquettes_differentes"] = len(other_label)
    if train_test:
        warnings.append(f"{len(train_test)} images présentes dans Training ET Testing "
                        "(fuite de données : elles seront retirées par l'étape split)")
    if other_label:
        warnings.append(f"{len(other_label)} images identiques avec des classes différentes")

    train_counts = [c for c in report["comptes"].get("Training", {}).values() if c > 0]
    if train_counts and max(train_counts) / min(train_counts) > 3:
        warnings.append("classes très déséquilibrées dans Training (rapport > 3)")

    report["erreurs"] = errors
    report["avertissements"] = warnings
    report["valide"] = not errors
    return errors, warnings, report


def main():
    params = load_params()
    raw_dir = ROOT / params["data"]["raw_dir"]
    errors, warnings, report = validate(raw_dir, params["validation"])

    for split, counts in report["comptes"].items():
        print(f"{split:9s}: " + " | ".join(f"{c}={n}" for c, n in counts.items()))
    print(f"Doublons : {report['doublons']} (dont Training/Testing : {report['doublons_train_test']})")
    for w in warnings:
        print(f"AVERTISSEMENT : {w}")

    out = ROOT / "reports" / "data_validation.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    if errors:
        for e in errors[:20]:
            print(f"ERREUR : {e}")
        print(f"VALIDATION ÉCHOUÉE : {len(errors)} erreur(s).")
        sys.exit(1)
    print("VALIDATION OK : les images peuvent être utilisées.")


if __name__ == "__main__":
    main()
