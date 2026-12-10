# Classification de tumeurs cérébrales sur IRM : chaîne MLOps à deux modèles

Projet MLOps : à partir d'une coupe d'IRM cérébrale, prédire **gliome**, **méningiome**, **tumeur hypophysaire** ou **pas de tumeur**, et construire toute la chaîne qui livre, surveille et met à jour le modèle.

> ⚠️ Projet pédagogique. Ce n'est **pas** un outil de diagnostic médical.

```
pipeline DVC (validate → split → simulate_drift → prepare → train_cnn ∥ train_mobilenet → evaluate → select)
  → API Flask + page web → tests pytest → Git/DVC (branches, PR) → CI GitHub Actions
  → Docker (onnxruntime, sans PyTorch) → CD sur ghcr.io → monitoring (dérive + désaccord) → réentraînement
```

## Les deux modèles

| | `cnn` | `mobilenet` |
|---|---|---|
| Principe | Petit CNN entraîné de zéro | MobileNetV2 pré-entraîné (ImageNet), toutes les couches réentraînées |
| Paramètres | ~98 000 | ~2,2 millions |
| Export | ONNX | ONNX |

Les deux sont entraînés à chaque `dvc repro` et évalués sur le même test. L'étape `select` applique la **porte de qualité** (`tumor_recall ≥ 0.90` et `macro_f1 ≥ 0.80`) : le meilleur modèle qui la passe devient **champion** et répond aux utilisateurs ; l'autre est **challenger** et tourne en *shadow* sur chaque image. Un désaccord croissant entre les deux est un signal d'alerte, même sans connaître le vrai diagnostic.

## Résultats (jeu de test : 1 584 IRM)

| Version | Champion | accuracy | macro-F1 | tumor_recall | tumeurs manquées |
|---|---|---|---|---|---|
| Initiale (MobileNet gelé) | mobilenet | 0.843 | 0.839 | 0.944 | 66 |
| MobileNet dégelé (PR #1) | mobilenet | 0.934 | 0.932 | 0.963 | 44 |
| Réentraîné après dérive (PR #2) | mobilenet | 0.931 | 0.930 | 0.976 | 29 |

Le CNN reste challenger : il ne passe pas la porte (macro-F1 ≈ 0.76–0.79).

**Dérive simulée** (« nouvel appareil IRM » : images plus sombres, floues, bruitées), mesurée sur les mêmes 163 images :

| Champion | tumor_recall nouvel appareil | macro-F1 nouvel appareil | tumor_recall test normal |
|---|---|---|---|
| Avant réentraînement | 0.872 ❌ | 0.872 | 0.963 |
| Après réentraînement | **0.976** | **0.933** | **0.976** |

Le monitoring l'a détectée sans étiquettes (luminosité et contraste décalés de 1,5 à 2 σ, confiance du champion 0.974 → 0.890), puis confirmée avec étiquettes (`tumor_recall` 0.963 → 0.865).

## Données

[Brain Tumor MRI Dataset](https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset) (Kaggle, M. Nickparvar) : 7 200 images, 4 classes, dossiers `Training/` et `Testing/`. La validation trouve 153 doublons, aucun entre Training et Testing ; l'étape `split` les retire.

Images et modèles sont versionnés avec **DVC** et stockés sur **Backblaze B2** (compatible S3). Git ne contient que les « fiches » (`data/raw.dvc`, `dvc.lock`), les paramètres, le code et les métriques.

## Lancer le projet

```bash
python3 -m venv venv && source venv/bin/activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-train.txt

# Données : décompresser l'archive Kaggle dans data/raw (Training/, Testing/)
# ou, avec un accès au stockage DVC : dvc pull
dvc repro            # n'exécute que les étapes dont le code, les données ou les paramètres ont changé
dvc metrics show
pytest -v            # 30 tests

python -m src.app    # http://localhost:5000
```

| Route | Rôle |
|---|---|
| `GET /` | Page web « notice et étiquette » : les deux modèles, la notice du champion, le simulateur de dérive, la surveillance |
| `GET /health` | État de l'API, champion et challenger |
| `POST /predict` | Réponse du champion (`?model=challenger` pour l'autre) |
| `POST /compare` | Réponses des deux modèles + accord + statistiques de l'image (écart à la référence en σ) ; `?journal=0` : ni journal ni compteurs |
| `GET /metrics` | Compteurs, taux de désaccord |
| `GET /info` | Registre, porte de qualité, seuils de surveillance, métriques des deux modèles, version |
| `GET /exemples` | Plateau d'exemples (`examples/plateau/` : 8 IRM de test, 4 du « nouvel appareil ») |

Avec Docker (image publiée par la CD à chaque tag `v*`) :

```bash
docker run -d -p 5000:5000 ghcr.io/zday00/brain-tumor-mlops:latest
```

La page web présente chaque modèle comme un médicament : une **étiquette** par modèle (bandeau de la couleur de la classe prédite), un encadré **« Interaction »** quand le champion et le challenger ne sont pas d'accord, et la **notice** du champion (sa *model card* : composition, porte de qualité, effets indésirables, contre-indications, surveillance). Le simulateur **« nouvel appareil IRM »** assombrit, floute et bruite l'image dans le navigateur (mêmes transformations que `src/simulate_drift.py`) et renvoie chaque réglage aux deux modèles avec `journal=0`, pour ne pas fausser le monitoring. Une image est dite *hors distribution* au-delà de `monitoring.image_threshold` (2 σ) ; la dérive d'un lot se juge sur sa moyenne avec `monitoring.drift_threshold` (0,5 σ).

Monitoring :

```bash
python -m src.monitor logs/predictions.csv      # journal de l'API (sans étiquettes)
python -m src.monitor data/new/production       # lot étiqueté
```

## CI / CD

- **CI** (`.github/workflows/ci.yml`, push et PR sur `main` / `develop`) : `dvc pull` des deux modèles, contrôle de cohérence du pipeline (`src/check_pipeline.py` : code, paramètres et `dvc.lock` à jour), porte de qualité, `dvc metrics show`, tests, build Docker. La CI ne réentraîne pas : entraîner deux réseaux sur le serveur gratuit de GitHub serait trop long.
- **CD** (`.github/workflows/cd.yml`, tag `v*`) : `dvc pull` des modèles, build et publication de l'image sur `ghcr.io`.

La CI ne télécharge que les 2 modèles, pas les 7 200 images : un `dvc pull` complet coûte ~7 600 téléchargements, au-delà du quota gratuit quotidien de Backblaze B2 (2 500).

## Organisation Git

`main` (versions taguées) ← `develop` ← branches `feature/...`, fusionnées par Pull Request après une CI verte, avec `dvc metrics diff` dans la description.

## Limites

- **Biais de source** : les images *notumor* viennent d'un autre jeu (Br35H) que les images avec tumeur. Le modèle peut reconnaître la source plutôt que la tumeur (recall *notumor* = 1.0, 0 fausse alerte : à vérifier, par exemple avec Grad-CAM).
- **Gliome** : classe la plus difficile (recall ≈ 0.78), et l'auteur du jeu signale des étiquettes corrigées dans cette classe.
- La dérive est **simulée** (assombrissement, flou, bruit), pas issue d'un vrai second appareil.
