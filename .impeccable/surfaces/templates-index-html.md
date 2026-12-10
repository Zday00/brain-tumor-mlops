---
version: 1
slug: "templates-index-html"
primary_target: "templates/index.html"
related_targets: ["src/app.py"]
---

## Scope

Surface: the single page `templates/index.html` served by `GET /` of the Flask API (`src/app.py`). Mode: **Operate** (a working demo tool), code-led. Audience: the teaching jury at the soutenance, on a laptop or a projector; the student drives the page. Language: French.

Job of the page: analyse one brain MRI with both models and make the MLOps machinery visible: champion vs challenger (shadow), quality gate, model card, live drift simulation, monitoring counters. Every number comes from the pipeline's real files; nothing invented.

## Direction contract

THESIS: Each model is delivered like a medicine: a printed label per model and a package leaflet (notice) that is the model card. Refuses the category default: dark medical-AI dashboard with neon accents, or the white SaaS sidebar-and-cards dashboard.

OWN-WORLD: French medicine box and leaflet. Ground: off-white coated board #F4F6F5; ink #13212B; box identity band deep teal #0B5D6B (header). One flat colour per class, used only to code the predicted class and states: glioma #D2452B, meningioma #2F6FB3, notumor #2E8B57, pituitary #7A4FB0. Flat colour only: no gradient, no shadow, no glass. Hairline borders #D5DBD9. Type: system grotesk stack ("Helvetica Neue", Arial, sans-serif) like pharma packaging, tabular numerals for every figure; leaflet sections in small caps-like uppercase labels with letter-spacing; fine print sized for a projector (never under 13 px). A row of small embossed dots in the header as the Braille nod, purely decorative and aria-hidden. Raises kept from declined challengers: both models drawn at the same scale on one shared baseline; one figure owns each panel, with generous empty space; the next MRI is one click away in an example tray; colour codes class and state only.

STORY: The jury sees an MRI dropped in, two labels print side by side (champion and challenger), understands at once whether they agree; reads in the notice why this champion was chosen (quality gate numbers), what it must not be used for (not a medical tool, other scanners = drift); then the student drags the "nouvel appareil IRM" sliders and the jury watches both labels change their answer while the drift gauge crosses its threshold. The jury leaves convinced the student understands champion/challenger, model cards, drift and monitoring.

FIRST VIEWPORT (1440×900): teal header band 64-72 px: product name "IRM · Tumeurs cérébrales", subline "2 modèles · porte de qualité · monitoring", version chip (from /info), Braille dots at right. Below, three columns (≈ 320 px | flexible | ≈ 380 px), 32 px gutters:
- Left "Déposer une IRM": drop zone (click or drag, input name `image`, accept jpg/jpeg/png) showing the preview once loaded; under it "Plateau d'exemples": 8 thumbnails (served by a new route, see Implementation) each with its true-class colour bar; then the drift simulator "Simuler un nouvel appareil IRM": 3 native range inputs (luminosité 0.3-1.0, flou 0-3 px, bruit 0-30) + reset.
- Centre: two printed labels side by side, equal width, same scale. Each label: class-colour band with the class name in French (Gliome, Méningiome, Pas de tumeur, Tumeur hypophysaire) at ~26 px bold; role line ("Champion · MobileNetV2" / "Challenger · CNN · en ombre"); confidence at ~44 px tabular; 4 probability bars on one shared 0-100 % axis, each bar in its class colour; latency in ms. Under the labels, full width: the agreement strip: agree = quiet teal-ink line "Les deux modèles sont d'accord"; disagree = white panel with 6 px vermillion left rule titled "Interaction : les deux modèles ne sont pas d'accord" + one line on why it matters (logged, feeds the disagreement signal). Under it the drift gauge for the current image: brightness and contrast as distance from the training reference in σ, with the threshold (0.5 σ) marked; "hors distribution" state in amber when over.
- Right "Notice du modèle champion" (leaflet): Indications; Composition (architecture, parameters, ONNX size, latency); Porte de qualité (tumor_recall and macro_f1 vs thresholds, pass/fail for both models); Contre-indications (not a medical tool, no authorization, other scanners → drift, source bias of the notumor class); Surveillance (live counters from /metrics: analyses, per class, disagreements, disagreement rate vs 20 % threshold).
Footer 44 px: "Projet pédagogique MLOps. Ce n'est pas un outil de diagnostic médical." + version.
Empty state (before any image): labels show a dashed outline and "Déposez une IRM ou choisissez un exemple", notice and surveillance already filled from /info and /metrics.

FORM: Notice & étiquette (French medicine box and leaflet), candidate 3 of 7 of the grounded list; seed:8c878c2805f795b0. Signature move: the two class-band labels that visibly match or clash, plus the "Interaction" warning. Signature interaction: the drift simulator sliders re-run both models live.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Implementation notes (must keep the 24 tests green)

- Keep every existing route, the field name `image`, and response keys unchanged (tests in `tests/test_api.py`). Additive changes only.
- Add `GET /info`: JSON with registry (champion, challenger, scores, critère), quality gate thresholds and monitoring thresholds from `params.yaml`, per-model metrics from `reports/metrics_*.json` (accuracy, macro_f1, tumor_recall, tumeurs_manquees, fausses_alertes, latence_ms, taille_mo, recall_par_classe), `reports/reference_stats.json`, `n_params` from `reports/train_*.json` when present, and the version (env var `APP_VERSION`, default from `git describe` at build time or "dev"). Add a test for it.
- `POST /compare`: add (do not rename) an `image` object with `luminosite`, `contraste`, their σ distance to the reference and a `hors_distribution` bool; add per-model `latence_ms`. Add optional query `journal=0` so the drift-simulator requests are NOT written to `logs/predictions.csv` and not counted in /metrics (otherwise the simulator pollutes monitoring). Add tests for both.
- Example tray: add `GET /exemples` (list) and `GET /exemples/<name>` (file) serving a small committed folder of ~8 test-set MRIs (2 per class) plus 4 "nouvel appareil" images; copy them into `examples/` and make sure the Dockerfile copies that folder (today `.dockerignore` excludes `examples/`: change it, keep the images small).
- Drift simulator: client-side, on a `<canvas>`: brightness multiply, blur via `ctx.filter = "blur(px)"`, Gaussian-ish noise; export PNG blob; POST to `/compare?journal=0`, debounced ~150 ms, cancel in-flight requests with AbortController.
- Session history: last 6 analyses in memory (thumbnail, champion class, agree/disagree), clickable to restore.
- No CDN, no external font, no build step: one template with inline CSS/JS (works offline in Docker). Accessible: labels, focus states, results announced with aria-live, class never conveyed by colour alone (always the class name).
- Verify: `pytest` (all pass), run `python -m src.app`, capture desktop 1440×900 and mobile 390 px, then rebuild Docker image and check the page inside it.

## Unresolved

- Whether to show the source-bias warning (notumor = Br35H) in the notice: recommended yes, one line.
