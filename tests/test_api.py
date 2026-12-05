import io

import pytest

from src.config import ROOT

pytestmark = pytest.mark.skipif(not (ROOT / "models" / "registry.json").exists(),
                                reason="lancer d'abord dvc repro / dvc pull")


@pytest.fixture
def client(tmp_path, monkeypatch):
    from src import app as app_module
    monkeypatch.setattr(app_module, "LOG_FILE", tmp_path / "predictions.csv")
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.get_json()["status"] == "ok"


def test_prediction_valide(client, png_bytes):
    r = client.post("/predict", data={"image": (png_bytes, "irm.png")})
    body = r.get_json()
    assert r.status_code == 200
    assert body["classe"] in body["probabilites"]
    assert 0 <= body["confiance"] <= 1


def test_compare_renvoie_les_deux_modeles(client, png_bytes):
    body = client.post("/compare", data={"image": (png_bytes, "irm.png")}).get_json()
    assert {"champion", "challenger", "accord"} <= body.keys()


def test_sans_fichier_renvoie_400(client):
    assert client.post("/predict", data={}).status_code == 400


def test_fichier_qui_n_est_pas_une_image_renvoie_400(client):
    r = client.post("/predict", data={"image": (io.BytesIO(b"bonjour"), "irm.png")})
    assert r.status_code == 400


def test_mauvais_format_renvoie_400(client):
    r = client.post("/predict", data={"image": (io.BytesIO(b"bonjour"), "notes.txt")})
    assert r.status_code == 400


def test_modele_inconnu_renvoie_400(client, png_bytes):
    r = client.post("/predict?model=autre", data={"image": (png_bytes, "irm.png")})
    assert r.status_code == 400
