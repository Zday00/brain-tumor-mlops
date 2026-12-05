"""Porte de qualité + choix du champion et du challenger."""
import json
import sys

from src.config import MODEL_NAMES, ROOT, load_params


def passes_gate(m, gate):
    return m["tumor_recall"] >= gate["min_tumor_recall"] and m["macro_f1"] >= gate["min_macro_f1"]


def choose(metrics, gate, key):
    """Renvoie (champion, challenger) ou None si aucun modèle ne passe la porte."""
    ok = {n for n, m in metrics.items() if passes_gate(m, gate)}
    if not ok:
        return None
    # Passe la porte d'abord, puis meilleure métrique, puis plus rapide
    ranked = sorted(metrics, key=lambda n: (n in ok, metrics[n][key], -metrics[n]["latence_ms"]),
                    reverse=True)
    return ranked[0], ranked[1]


def main():
    params = load_params()
    gate, key = params["quality_gate"], params["selection"]["metric"]
    metrics = {n: json.loads((ROOT / "reports" / f"metrics_{n}.json").read_text(encoding="utf-8"))
               for n in MODEL_NAMES}

    for n, m in metrics.items():
        status = "OK" if passes_gate(m, gate) else "ÉCHEC"
        print(f"{n:10s} tumor_recall={m['tumor_recall']:.3f} macro_f1={m['macro_f1']:.3f} -> {status}")

    result = choose(metrics, gate, key)
    if result is None:
        print(f"PORTE DE QUALITÉ ÉCHOUÉE : aucun modèle n'atteint tumor_recall >= "
              f"{gate['min_tumor_recall']} et macro_f1 >= {gate['min_macro_f1']}.")
        sys.exit(1)

    champion, challenger = result
    registry = {
        "champion": champion,
        "challenger": challenger,
        "challenger_passe_la_porte": passes_gate(metrics[challenger], gate),
        "critere": key,
        "img_size": params["data"]["img_size"],
        "scores": {n: metrics[n][key] for n in MODEL_NAMES},
    }
    (ROOT / "models" / "registry.json").write_text(json.dumps(registry, indent=2), encoding="utf-8")
    print(f"PORTE DE QUALITÉ OK : champion = {champion}, challenger = {challenger}")


if __name__ == "__main__":
    main()
