import shutil

from src.validate_data import validate
from tests.conftest import RULES


def test_jeu_valide(fake_raw):
    errors, _, report = validate(fake_raw, RULES)
    assert errors == []
    assert report["valide"]


def test_detecte_une_classe_manquante(fake_raw):
    shutil.rmtree(fake_raw / "Training" / "glioma")
    errors, _, _ = validate(fake_raw, RULES)
    assert any("classe manquante" in e for e in errors)


def test_detecte_une_image_corrompue(fake_raw):
    (fake_raw / "Training" / "pituitary" / "cassee.jpg").write_bytes(b"pas une image")
    errors, _, _ = validate(fake_raw, RULES)
    assert any("illisible" in e for e in errors)


def test_detecte_une_fuite_train_test(fake_raw):
    shutil.copy(fake_raw / "Training" / "glioma" / "glioma_0.png",
                fake_raw / "Testing" / "glioma" / "copie.png")
    _, warnings, report = validate(fake_raw, RULES)
    assert report["doublons_train_test"] == 1
    assert any("fuite" in w for w in warnings)
