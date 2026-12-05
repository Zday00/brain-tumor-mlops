"""Entraîne un des deux modèles puis l'exporte en ONNX.

    python -m src.train --model cnn        # petit CNN entraîné de zéro
    python -m src.train --model mobilenet  # MobileNetV2 pré-entraîné (transfer learning)
"""
import argparse
import copy
import json
import time

import numpy as np
import onnxruntime as ort
import torch
import torch.nn as nn
from sklearn.metrics import f1_score

from src.config import CLASSES, MODEL_NAMES, ROOT, load_params
from src.preprocess import to_model_input


def build_model(name, cfg):
    n_classes = len(CLASSES)
    if name == "cnn":
        def block(c_in, c_out):
            return [nn.Conv2d(c_in, c_out, 3, padding=1), nn.BatchNorm2d(c_out),
                    nn.ReLU(), nn.MaxPool2d(2)]
        return nn.Sequential(
            *block(3, 16), *block(16, 32), *block(32, 64), *block(64, 128),
            nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3), nn.Linear(128, n_classes))

    from torchvision.models import MobileNet_V2_Weights, mobilenet_v2
    model = mobilenet_v2(weights=MobileNet_V2_Weights.IMAGENET1K_V1)
    if cfg.get("freeze_backbone", True):
        for p in model.features.parameters():
            p.requires_grad = False
    model.classifier[1] = nn.Linear(model.last_channel, n_classes)
    return model


def batches(X, y, batch_size, rng=None):
    idx = rng.permutation(len(X)) if rng is not None else np.arange(len(X))
    for i in range(0, len(idx), batch_size):
        j = idx[i:i + batch_size]
        yield torch.from_numpy(to_model_input(X[j])), torch.from_numpy(y[j])


def macro_f1(model, X, y):
    model.eval()
    preds = []
    with torch.no_grad():
        for xb, _ in batches(X, y, 128):
            preds.append(model(xb).argmax(1).numpy())
    return f1_score(y, np.concatenate(preds), average="macro")


def export_onnx(model, path, size, X_check):
    dummy = torch.randn(1, 3, size, size)
    torch.onnx.export(model, (dummy,), str(path), input_names=["image"], output_names=["logits"],
                      dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}},
                      opset_version=18, dynamo=True, external_data=False)
    # Vérification : le modèle ONNX donne les mêmes sorties que le modèle PyTorch
    x = to_model_input(X_check)
    with torch.no_grad():
        expected = model(torch.from_numpy(x)).numpy()
    session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    got = session.run(None, {session.get_inputs()[0].name: x})[0]
    if not np.allclose(expected, got, atol=1e-3):
        raise RuntimeError("Export ONNX incorrect : sorties différentes de PyTorch")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=MODEL_NAMES, required=True)
    name = parser.parse_args().model

    params = load_params()
    cfg = params["models"][name]
    seed = params["data"]["random_state"]
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)

    data = ROOT / "data" / "processed"
    train, val = np.load(data / "train.npz"), np.load(data / "val.npz")
    X_tr, y_tr, X_va, y_va = train["X"], train["y"], val["X"], val["y"]
    size = X_tr.shape[1]

    model = build_model(name, cfg)
    frozen = name == "mobilenet" and cfg.get("freeze_backbone", True)
    optimizer = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=cfg["lr"])
    counts = np.bincount(y_tr, minlength=len(CLASSES))
    weights = torch.tensor(counts.sum() / (len(CLASSES) * np.maximum(counts, 1)), dtype=torch.float32)
    loss_fn = nn.CrossEntropyLoss(weight=weights)   # compense le déséquilibre des classes

    print(f"Modèle : {name} | train={len(y_tr)} val={len(y_va)} | image {size}x{size}")
    best_f1, best_state, history, start = -1.0, None, [], time.time()
    for epoch in range(1, cfg["epochs"] + 1):
        model.train()
        if frozen:
            model.features.eval()   # garde les statistiques BatchNorm d'ImageNet
        total = 0.0
        for xb, yb in batches(X_tr, y_tr, cfg["batch_size"], rng):
            flip = torch.rand(len(xb)) < 0.5                  # augmentation : miroir horizontal
            xb = torch.where(flip[:, None, None, None], xb.flip(-1), xb)
            optimizer.zero_grad()
            loss = loss_fn(model(xb), yb)
            loss.backward()
            optimizer.step()
            total += loss.item() * len(yb)
        f1 = macro_f1(model, X_va, y_va)
        history.append({"epoch": epoch, "loss": round(total / len(y_tr), 4), "val_macro_f1": round(f1, 4)})
        print(f"epoch {epoch:2d} | loss {total / len(y_tr):.4f} | val macro-F1 {f1:.4f}")
        if f1 > best_f1:
            best_f1, best_state = f1, copy.deepcopy(model.state_dict())

    model.load_state_dict(best_state)
    model.eval()
    out = ROOT / "models" / f"{name}.onnx"
    out.parent.mkdir(parents=True, exist_ok=True)
    export_onnx(model, out, size, X_va[:8])

    report = {"model": name, "best_val_macro_f1": round(best_f1, 4),
              "n_params": sum(p.numel() for p in model.parameters()),
              "duree_s": round(time.time() - start, 1),
              "date": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "history": history}
    (ROOT / "reports" / f"train_{name}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Meilleur val macro-F1 : {best_f1:.4f} | modèle exporté : models/{name}.onnx")


if __name__ == "__main__":
    main()
