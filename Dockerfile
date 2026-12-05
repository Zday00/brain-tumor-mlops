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

# 5. Port de l'API et serveur de production (gunicorn)
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "src.app:app"]
