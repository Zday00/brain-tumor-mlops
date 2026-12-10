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


def test_compare_donne_les_stats_de_l_image_et_les_latences(client, png_bytes):
    body = client.post("/compare", data={"image": (png_bytes, "irm.png")}).get_json()
    image = body["image"]
    # png_bytes : image uniforme gris 120 -> luminosité 120, contraste 0, très loin de la référence
    assert image["luminosite"] == pytest.approx(120, abs=1) and image["contraste"] == 0
    assert image["ecart_luminosite_sigma"] > image["seuil_sigma"]
    assert image["hors_distribution"] is True
    assert body["champion"]["latence_ms"] >= 0 and body["challenger"]["latence_ms"] >= 0


def test_compare_journal_0_ne_compte_ni_ne_journalise(client, png_bytes, tmp_path):
    avant = client.get("/metrics").get_json().get("total", 0)
    r = client.post("/compare?journal=0", data={"image": (png_bytes, "irm.png")})
    assert r.status_code == 200 and r.get_json()["journal"] is False
    assert client.get("/metrics").get_json().get("total", 0) == avant
    assert not (tmp_path / "predictions.csv").exists()


def test_compare_par_defaut_journalise(client, png_bytes, tmp_path):
    avant = client.get("/metrics").get_json().get("total", 0)
    client.post("/compare", data={"image": (png_bytes, "irm.png")})
    assert client.get("/metrics").get_json()["total"] == avant + 1
    assert (tmp_path / "predictions.csv").exists()


def test_info_decrit_les_modeles_et_les_seuils(client):
    body = client.get("/info").get_json()
    assert body["version"]
    assert {"champion", "challenger"} <= body["registre"].keys()
    assert {"min_tumor_recall", "min_macro_f1"} <= body["porte_de_qualite"].keys()
    assert {"drift_threshold", "image_threshold"} <= body["surveillance"].keys()
    champion = body["modeles"][body["registre"]["champion"]]
    assert {"macro_f1", "tumor_recall", "latence_ms", "taille_mo"} <= champion.keys()
    assert {"brightness", "contrast"} <= body["reference"].keys()


def test_exemples_liste_et_sert_les_images(client):
    exemples = client.get("/exemples").get_json()
    assert len(exemples) >= 8
    assert all(e["classe"] in ("glioma", "meningioma", "notumor", "pituitary") for e in exemples)
    r = client.get(exemples[0]["url"])
    assert r.status_code == 200 and r.mimetype.startswith("image/")


def test_exemple_inconnu_ou_hors_dossier_renvoie_404(client):
    assert client.get("/exemples/absent.png").status_code == 404
    assert client.get("/exemples/..%2Fapp.py").status_code == 404
