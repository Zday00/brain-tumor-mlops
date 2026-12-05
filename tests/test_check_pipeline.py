from src.check_pipeline import problems


def test_donnees_absentes_ignorees():
    status = {"data/raw.dvc": [{"changed outs": {"data/raw": "deleted"}}],
              "prepare": [{"changed deps": {"data/splits": "deleted"}},
                          {"changed outs": {"data/processed": "not in cache"}}]}
    assert problems(status) == []


def test_code_modifie_detecte():
    status = {"train_cnn": [{"changed deps": {"src/train.py": "modified"}}]}
    assert problems(status) == ["train_cnn : changed deps src/train.py modified"]


def test_parametre_modifie_detecte():
    status = {"train_mobilenet": [{"changed deps": {"params.yaml": {"models.mobilenet.lr": "modified"}}}]}
    assert len(problems(status)) == 1


def test_commande_modifiee_detectee():
    assert problems({"select": ["changed command"]}) == ["select : changed command"]
