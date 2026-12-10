"""Vérifie, sans télécharger les images, que le pipeline commité est cohérent.

Utilisé par la CI : elle ne récupère que les 2 modèles (dvc pull train_cnn train_mobilenet).
Les données absentes apparaissent dans « dvc status » comme « deleted » ou « not in cache » :
c'est normal et ignoré. En revanche, un code, un paramètre ou une commande modifiés sans
relancer « dvc repro » font échouer la vérification.

    python -m src.check_pipeline
"""
import json
import subprocess
import sys

from src.config import ROOT

ABSENT = {"deleted", "not in cache"}


def problems(status):
    """Liste des incohérences dans la sortie de « dvc status --json »."""
    found = []
    for stage, changes in status.items():
        for change in changes:
            if isinstance(change, str):            # « changed command », « always changed »...
                found.append(f"{stage} : {change}")
                continue
            for kind, items in change.items():     # « changed deps » / « changed outs »
                for path, state in items.items():
                    if isinstance(state, dict):    # paramètres modifiés dans params.yaml
                        found += [f"{stage} : paramètre {k} {v}" for k, v in state.items()]
                    elif state not in ABSENT:
                        found.append(f"{stage} : {kind} {path} {state}")
    return found


def main():
    out = subprocess.run(["dvc", "status", "--json"], cwd=ROOT, capture_output=True,
                         text=True, check=True).stdout
    found = problems(json.loads(out or "{}"))

    validation = json.loads((ROOT / "reports" / "data_validation.json").read_text(encoding="utf-8"))
    if not validation["valide"]:
        found.append("le rapport de validation des données indique des erreurs")

    if found:
        for p in found:
            print(f"INCOHÉRENT : {p}")
        print("Pipeline pas à jour : lancer 'dvc repro', puis git commit et dvc push.")
        sys.exit(1)
    print("Pipeline à jour : code, paramètres, dvc.lock et modèles sont cohérents.")


if __name__ == "__main__":
    main()
