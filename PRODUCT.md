# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: the teaching jury (enseignant, jury de soutenance) evaluating a 5th-year engineering MLOps project, watching a live demo on a laptop or a projector. Their job is to judge, within a few minutes, whether the student built and understood a real MLOps chain: two models, quality gate, champion / challenger, monitoring, drift, versioning. Secondary: the student presenting, who drives the page during the demo.

## Product Purpose

A web page served by the project's Flask API: upload a brain MRI slice, see what the two models answer (champion and challenger in shadow mode), and see the MLOps machinery around that answer. Success: the jury leaves convinced the student thought about the right things (why two models, why tumor recall, why disagreement and drift matter), not just that a classifier works.

## Positioning

Not a diagnostic tool and not a generic "upload an image, get a label" demo. The page shows the mechanism: every image goes through both models, the champion was chosen by a quality gate, disagreement and image drift are measured live and logged for monitoring.

## Operating Context

- Live demo during a soutenance, driven by the student, possibly projected. Example MRIs are prepared in an `images_test` folder (test-set images and "nouvel appareil" degraded images).
- Runs locally (`python -m src.app`) or from the Docker image published on ghcr.io; no internet access can be assumed inside the container.
- French UI.

## Capabilities and Constraints

- Endpoints (must stay unchanged, tested by pytest): `GET /`, `GET /health` (champion, challenger), `POST /predict` (`?model=challenger`), `POST /compare` (both models + `accord`), `GET /metrics` (counters, `taux_desaccord`). Form field name `image`. Accepted: jpg, jpeg, png, ≥ 64×64, ≤ 5 Mo.
- 4 classes: glioma, meningioma, notumor, pituitary. Champion = model passing the quality gate (`tumor_recall ≥ 0.90`, `macro_f1 ≥ 0.80`) with the best macro-F1; currently MobileNetV2 (fine-tuned), challenger = small CNN (fails the gate).
- Available facts the page may show: `models/registry.json`, `reports/metrics_*.json` (accuracy, macro-F1, tumor recall, missed tumors, false alarms, latency, size, per-class recall, drift metrics), `reports/reference_stats.json` (brightness / contrast reference used for drift), `params.yaml` (gate thresholds, monitoring thresholds).
- Plain HTML/CSS/JS in one Flask template; no build step, no external CDN (must work offline inside Docker).

## Evidence on Hand

Real metrics from the project's own pipeline (see `reports/`). No real patients, no clinical validation, no hospital partners: never claim any.

## Product Principles

1. Show the mechanism, not just the answer: both models, the gate, the signals.
2. Honest about limits: always state it is not a medical tool; low confidence and disagreement are surfaced, not hidden.
3. Every number on screen comes from the pipeline's real outputs.
4. Readable from the back of a room during a demo.

## Accessibility & Inclusion

Legible when projected (contrast, size); results not conveyed by color alone.
