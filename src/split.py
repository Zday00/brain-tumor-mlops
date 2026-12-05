"""Découpe train / val / réserve (pool) / test, sans doublons ni fuite de données."""
import csv
import hashlib
import random

from sklearn.model_selection import train_test_split

from src.config import CLASSES, ROOT, list_images, load_params

OUT_DIR = ROOT / "data" / "splits"


def collect(folder, max_per_class, seed):
    items = []
    for cls in CLASSES:
        paths = list_images(folder / cls)
        if max_per_class:
            paths = sorted(random.Random(seed).sample(paths, min(max_per_class, len(paths))))
        items += [(p.relative_to(ROOT).as_posix(), cls) for p in paths]
    return items


def write_csv(name, items):
    with open(OUT_DIR / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "label"])
        writer.writerows(items)


def main():
    d = load_params()["data"]
    raw = ROOT / d["raw_dir"]
    seed = d["random_state"]

    training = collect(raw / "Training", d["max_per_class"], seed)
    testing = collect(raw / "Testing", d["max_per_class"], seed)

    # Suppression des doublons : une image déjà vue dans Training ne peut pas servir de test
    seen = set()

    def dedupe(items):
        kept = []
        for path, label in items:
            digest = hashlib.md5((ROOT / path).read_bytes()).hexdigest()
            if digest not in seen:
                seen.add(digest)
                kept.append((path, label))
        return kept

    n_before = len(training) + len(testing)
    training, testing = dedupe(training), dedupe(testing)
    removed = n_before - len(training) - len(testing)

    labels = [label for _, label in training]
    rest, pool = train_test_split(training, test_size=d["pool_size"], stratify=labels,
                                  random_state=seed)
    val_share = d["val_size"] / (1 - d["pool_size"])
    train, val = train_test_split(rest, test_size=val_share,
                                  stratify=[label for _, label in rest], random_state=seed)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, items in [("train", train), ("val", val), ("pool", pool), ("test", testing)]:
        write_csv(name, items)
    print(f"Doublons retirés : {removed}")
    print(f"train={len(train)} val={len(val)} pool={len(pool)} test={len(testing)}")


if __name__ == "__main__":
    main()
