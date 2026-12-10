# 1. Image de base : Python 3.12 léger
FROM python:3.12-slim

# 2. Dossier de travail dans le conteneur
WORKDIR /app

# 3. Dépendances d'exécution uniquement : ni PyTorch, ni pytest, ni DVC
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Code, interface, et les DEUX modèles produits par « dvc repro »
COPY params.yaml .
COPY src/ src/
COPY templates/ templates/
COPY models/registry.json models/cnn.onnx models/mobilenet.onnx models/
COPY reports/reference_stats.json reports/metrics_cnn.json reports/metrics_mobilenet.json reports/
COPY reports/train_cnn.json reports/train_mobilenet.json reports/
COPY examples/plateau/ examples/plateau/

# Version affichée par la page (la CD passe le tag : --build-arg APP_VERSION=v1.2.0)
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

# 5. Port de l'API et serveur de production (gunicorn)
#    1 processus (compteurs /metrics cohérents), 4 fils pour servir en parallèle
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "src.app:app"]
