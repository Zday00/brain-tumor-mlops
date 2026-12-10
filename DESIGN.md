---
name: IRM · Tumeurs cérébrales
description: Two brain-MRI classifiers delivered like a French medicine, a printed label per model and a package leaflet as the model card.
colors:
  teal: "#0B5D6B"
  teal-deep: "#084852"
  teal-tint: "#E3EFF0"
  ground: "#F4F6F5"
  paper: "#FFFFFF"
  ink: "#13212B"
  ink-2: "#33444D"
  ink-3: "#4E5E66"
  line: "#D5DBD9"
  line-strong: "#9DB0B4"
  track: "#E3E8E6"
  image-well: "#1B2328"
  glioma: "#D2452B"
  meningioma: "#2F6FB3"
  notumor: "#2E8B57"
  pituitary: "#7A4FB0"
  amber: "#E9A21B"
  amber-tint: "#FDF3DD"
  amber-ink: "#6E4500"
  error-ink: "#9E2A16"
typography:
  display:
    fontFamily: "\"Helvetica Neue\", Helvetica, Arial, sans-serif"
    fontSize: "44px"
    fontWeight: 700
    lineHeight: 1.05
    letterSpacing: "-0.03em"
    fontFeature: "\"tnum\""
  headline:
    fontFamily: "\"Helvetica Neue\", Helvetica, Arial, sans-serif"
    fontSize: "25px"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.015em"
  title:
    fontFamily: "\"Helvetica Neue\", Helvetica, Arial, sans-serif"
    fontSize: "22px"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.01em"
    fontFeature: "\"tnum\""
  body:
    fontFamily: "\"Helvetica Neue\", Helvetica, Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "\"tnum\""
  body-sm:
    fontFamily: "\"Helvetica Neue\", Helvetica, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "\"tnum\""
  label:
    fontFamily: "\"Helvetica Neue\", Helvetica, Arial, sans-serif"
    fontSize: "13px"
    fontWeight: 700
    lineHeight: 1.45
    letterSpacing: "0.1em"
  fine-print:
    fontFamily: "\"Helvetica Neue\", Helvetica, Arial, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "\"tnum\""
rounded:
  none: "0px"
spacing:
  xxs: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "20px"
  xl: "28px"
  xxl: "40px"
components:
  box-band:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.paper}"
    typography: "{typography.title}"
    rounded: "{rounded.none}"
    padding: "10px 40px"
    height: "64px"
  version-chip:
    textColor: "{colors.paper}"
    typography: "{typography.fine-print}"
    rounded: "{rounded.none}"
    padding: "3px 10px"
  panel:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "20px"
  label-band-glioma:
    backgroundColor: "{colors.glioma}"
    textColor: "{colors.paper}"
    typography: "{typography.headline}"
    padding: "8px 20px"
    height: "52px"
  label-band-meningioma:
    backgroundColor: "{colors.meningioma}"
    textColor: "{colors.paper}"
    typography: "{typography.headline}"
    padding: "8px 20px"
    height: "52px"
  label-band-notumor:
    backgroundColor: "{colors.notumor}"
    textColor: "{colors.paper}"
    typography: "{typography.headline}"
    padding: "8px 20px"
    height: "52px"
  label-band-pituitary:
    backgroundColor: "{colors.pituitary}"
    textColor: "{colors.paper}"
    typography: "{typography.headline}"
    padding: "8px 20px"
    height: "52px"
  probability-track:
    backgroundColor: "{colors.track}"
    height: "9px"
  button-primary:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.paper}"
    rounded: "{rounded.none}"
    padding: "7px 12px"
  button-primary-hover:
    backgroundColor: "{colors.teal-deep}"
    textColor: "{colors.paper}"
  button-secondary:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "7px 12px"
  button-secondary-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  interaction-alert:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    padding: "10px 16px"
  out-of-range-note:
    backgroundColor: "{colors.amber-tint}"
    textColor: "{colors.amber-ink}"
    padding: "7px 12px"
  legal-footer:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink-3}"
    typography: "{typography.fine-print}"
    padding: "6px 40px"
    height: "44px"
---

# Design System: IRM · Tumeurs cérébrales

## Overview

**Creative North Star: "Notice & étiquette"**

Each model is delivered like a French medicine. The page is the box and its paperwork: a deep teal identity band across the top like the printed band of a pharmacy box (with a row of embossed Braille dots spelling "IRM"), two printed labels side by side, one per model, and a package leaflet (the notice) that is the model card. The register is regulatory print, not a dashboard: off-white coated board, flat inks, hairline rules, a utilitarian grotesk, and every figure set in tabular numerals so columns of numbers read like a dosage table.

Density is that of a leaflet: compact and legible from a projector, with one figure owning each panel (the class name and the confidence on each label, the σ marker on each gauge). Colour is rationed. Teal is the box; four flat class inks code the predicted class and nothing else; amber means "over a threshold". Everything else is ink on paper.

The world refuses the dark medical-AI dashboard with neon accents and the white SaaS sidebar-and-cards dashboard. Depth is never simulated: no gradient, no glass, no elevation shadow, no rounded corner.

**Key Characteristics:**
- Box band header in flat teal with a decorative, aria-hidden Braille "IRM" dot row.
- Printed labels: a full-bleed class-colour band carrying the French class name, then role line, 44px confidence, stacked probability bars on one shared 0–100 % axis, and small print (latency, lot).
- Leaflet sections headed by uppercase tracked labels, divided by hairlines; the EU black inverted triangle marks Surveillance.
- Square corners everywhere; 1px hairlines; flat fills.
- System grotesk stack, tabular numerals throughout, nothing under 13px.
- French UI copy, French number formatting (comma decimals, narrow space before %).

## Colors

Pharmacy board and ink, one teal identity, four flat class inks and an amber reserved for "over the threshold".

### Primary
- **Box Teal** (teal): the identity band of the box (header), the primary button, focus rings, selection, slider accents, the agreement line ("Les deux modèles sont d'accord") and the disagreement-rate fill while under threshold. Its darker step **Deep Box Teal** (teal-deep) is the primary button's hover only. **Teal Wash** (teal-tint) fills the drop zone while a file is dragged over it.

### Secondary: class inks
Four flat inks, one per class, used on the label band, the probability bar fill, the 5px bottom bar of example thumbnails, the 4px bottom bar of history thumbnails, and the legend and per-class counter squares.
- **Glioma Vermillion** (glioma): Gliome.
- **Meningioma Blue** (meningioma): Méningiome.
- **No-Tumour Green** (notumor): Pas de tumeur.
- **Pituitary Violet** (pituitary): Tumeur hypophysaire / Hypophyse.

The vermillion also carries the build's alert voice: the 6px left rule and warning triangle of the Interaction box, and the 2px underline on a failing quality-gate figure. It always comes with words ("Interaction : …", "échoue"), never as a bare fill.

### Tertiary: threshold amber
- **Threshold Amber** (amber): the drift-gauge marker once the image is outside the tolerated zone, the border of the out-of-distribution note, the disagreement-rate fill once over its limit.
- **Amber Wash** (amber-tint): background of the out-of-distribution note.
- **Amber Ink** (amber-ink): text inside amber states (note copy, over-threshold rate note, batch drift line). Amber itself is never used for text.

### Neutral
- **Coated Board** (ground): page background and the fixed legal footer.
- **Paper** (paper): panels, labels, buttons at rest; also the text colour on teal and class bands.
- **Ink** (ink): primary text, the secondary button border, the notice-head rule (2px), the selected-thumbnail outline, the gauge marker at rest.
- **Ink 2** (ink-2): leaflet prose, drop-zone copy, legend text.
- **Ink 3** (ink-3): panel headings, role lines, axis ticks, fine print, captions.
- **Hairline** (line): every 1px border and divider.
- **Strong Hairline** (line-strong): dashed outlines (drop zone, empty label), history hover border, scrollbar thumb.
- **Track** (track): empty bar and gauge tracks.
- **Image Well** (image-well): near-black ground behind MRI previews and thumbnails.
- **Error Ink** (error-ink): upload error text and the "désaccord" word in history.

### Named Rules
**The Class Owns The Colour Rule.** A class ink appears only to code that class, and always beside the class name in text. Colour never carries the class alone.

**The Amber Means Over Rule.** Amber appears only when a measured value crosses its threshold (image σ limit, disagreement-rate limit, batch drift). At rest, the same elements are ink or teal.

**The Flat Ink Rule.** Every fill is a single flat colour. No gradients, no transparency washes over imagery, no glass.

## Typography

**Display Font:** "Helvetica Neue" (with Helvetica, Arial, sans-serif)
**Body Font:** the same stack
**Label Font:** the same stack, uppercase and tracked

**Character:** one system grotesk, as on pharmaceutical packaging: neutral, dense, unmistakably printed. Hierarchy comes from size, weight and case, never from a second family. No web font is loaded.

### Hierarchy
- **Display** (700, 44px, 1.05, −0.03em): the confidence figure on each label. One per label.
- **Headline** (700, 25px, 1.1, −0.015em): the class name in the label band (23px under 560px). The notice title uses the same voice at 24px.
- **Title** (700, 22px, 1.15): the product name in the box band (20px under 820px) and the surveillance counters.
- **Body** (400, 15px, 1.45): page default; drop-zone filename.
- **Body small** (400, 14px): leaflet prose, bar rows, slider and gauge labels, buttons (700), the Interaction explanation. The working size of the page.
- **Label** (700, 13px, 0.1em, uppercase): panel headings, leaflet section heads (Indications, Composition, Porte de qualité, Surveillance, Effets indésirables, Contre-indications) and the label role line.
- **Fine print** (400, 13px): axis ticks, latency and lot, legend, history captions, the legal footer, the version chip (0.02em).

### Named Rules
**The 13 Pixel Floor Rule.** No text is set below 13px. The page is read from a projector.

**The Tabular Rule.** Every figure uses tabular numerals (set on body), so probabilities, σ values, counters and gate scores align in columns.

## Layout

Three columns on desktop: left `minmax(260px, 300px)` (drop zone, example tray, history), centre flexible (the two labels, the agreement line, the drift simulator), right `minmax(300px, 360px)` (the notice). Gaps are 20px vertical by 28px horizontal; page padding 20px 40px; content capped at 1680px and centred. The box band is at least 64px tall; the legal footer is fixed to the bottom at 44px and the body reserves that space.

The two labels sit in an equal two-column grid (gap 20px), same height, same scale. The simulator splits into sliders and gauges (1fr : 1.1fr, gap 28px).

Spacing steps in use: 4, 8, 12, 16, 20, 28, 40px. Panels pad 20px; label bodies pad 12px 20px; leaflet sections pad 12px 0.

Responsive: under 1240px the notice drops under the two working columns, its sections flow in two text columns (gap 32px, no section split), side padding becomes 24px. Under 820px everything is one column in task order (drop zone, labels, simulator, history, notice); the page scrolls to the labels after an analysis; padding 16px; the footer drops the version. Under 560px the two labels stack.

## Elevation & Depth

The system is flat. Depth is printed, not lit: panels are paper on coated board separated by 1px hairlines, the notice head by a 2px ink rule, and state is shown by border change (dashed for empty, solid teal for drag-over, ink outline for selected). The single `box-shadow` in the build is a 1px inset ink line that doubles the border of the current history entry; it is a border, not an elevation.

### Named Rules
**The Flat Board Rule.** No drop shadows, no glow, no blur behind surfaces. If something must stand forward, give it a heavier rule or an ink outline.

## Shapes

Square corners throughout (0px): panels, labels, buttons, chips, thumbnails, bars, gauge marker. Borders are 1px hairlines; 2px dashed for empty and drop states; 2px ink outline with 2px offset for selection and focus. Coloured edges carry meaning: the 5px class bar under example thumbnails, the 4px bar under history thumbnails, the 6px vermillion left rule of the Interaction box. Bars and tracks are plain rectangles (9px probability tracks, 18px gauge track, 10px rate track). The only non-rectangular marks are the Braille dots, the black inverted triangle of Surveillance, and line icons (check, cross, warning triangle) drawn as inline SVG.

## Components

### Box Band (header)
Flat teal band, at least 64px, padding 10px 40px. Product name in white Title; subline in a pale teal (#CFE3E6) at 14px; at the right a version chip (square, 1px white border at 45 % opacity, 13px) and the Braille "IRM" dot row (white at 78 %, aria-hidden).

### Printed Label (signature)
- **Band:** full-width class-colour band, min 52px, white Headline class name in French. Background eases between classes (0.25s).
- **Role line:** Label style in ink-3: "Champion · MobileNetV2" or "Challenger · CNN · en ombre".
- **Confidence:** Display figure plus "confiance" in 14px ink-3. Never shows "100 %": above 0.9995 it reads "> 99,9 %".
- **Probability bars:** four rows (name left, value right), each over a 9px track in the class ink; the predicted class row is bold. Fills animate width (0.3s). Both labels share one 0 / 25 / 50 / 75 / 100 % axis drawn under a 1px ink-3 rule.
- **Small print:** hairline-topped strip, fine print: latency in ms, lot (version), and when the true class is known "vraie classe : … → juste/faux" with the verdict in bold ink.
- **Empty:** dashed strong-hairline outline, transparent band with a dashed bottom and 17px ink-3 prompt, placeholder dashes.
- **Busy:** whole label at 60 % opacity while a request runs.

### Agreement line and Interaction box
Agree: a single 16px bold teal line with a check icon, no box. Disagree: a paper box with a 6px vermillion left rule, a 17px bold title with the warning triangle ("Interaction : les deux modèles ne sont pas d'accord") and one 14px ink-2 line explaining that the disagreement is logged and feeds monitoring. Simulated results carry a quiet "image simulée, non journalisée" tag.

### Drift Gauge (signature)
An 18px track spanning −3σ to +3σ, a pale grey-green tolerated zone (#C9D8D6) sized to the σ limit, a 1px ink centre tick at the reference, and a 12×28px ink marker with a 2px paper border that slides (0.3s). Outside the limit the marker turns amber with an ink border. Value shown as "+0,58 σ" in bold. Under it a bordered note; out of distribution it takes amber wash, amber border and amber-ink text.

### Buttons
- **Shape:** square (0px), 1px border, 14px bold, padding 7px 12px.
- **Primary:** teal fill, white text; hover deep teal.
- **Secondary:** paper fill, ink border and text; hover inverts to ink fill, white text.
- **Disabled:** 45 % opacity, not-allowed cursor. Focus: 2px teal outline, 2px offset.

### Inputs
- **Drop zone:** 2px dashed strong-hairline frame, 100px image-well preview beside the copy; hover turns the border teal; drag-over turns it solid teal on teal wash; focus-within draws the teal outline.
- **Sliders:** native range inputs with teal accent, label and bold value on one line above.

### Example Tray and History chips
Tray: a four-up grid of square MRI thumbnails on the image well, 1px hairline, 5px bottom bar in the true class ink; hover dims the image to 82 %; the pressed thumbnail gets a 2px ink outline. A two-column legend of 12px class squares sits under the tray. History: two-up chips (32px thumbnail with 4px class bar, class name in bold, "accord" or "désaccord" in error ink); the current one is ringed in ink.

### Leaflet (notice)
Notice head: 24px bold title, 14px ink-2 subline, 2px ink rule under. Sections separated by hairlines, each headed by a Label-style uppercase head; prose 14px ink-2. The quality-gate table is right-aligned numerals with hairline rows, 13px ink-3 headers, failing figures underlined in 2px vermillion, and "passe / échoue" in bold ink with a check or cross. Surveillance carries the black inverted triangle before its head, three 22px bold counters, a per-class two-column list with class squares, and a 10px rate track with an ink limit tick that turns amber over threshold.

### Legal Footer
Fixed to the bottom, 44px, coated-board background, hairline top, fine print in ink-3 with "Ce n'est pas un outil de diagnostic médical." in bold ink, version at the right.

## Do's and Don'ts

### Do:
- **Do** keep every fill flat and every corner square (0px).
- **Do** use class inks only for the predicted or true class, always next to the French class name.
- **Do** reserve amber for values over a threshold, with amber-ink for any text in that state.
- **Do** draw both models' labels at the same scale on one shared 0–100 % axis.
- **Do** set all figures in tabular numerals with French formatting (comma decimals, narrow space before %).
- **Do** head leaflet sections with the 13px bold uppercase label tracked at 0.1em.
- **Do** separate surfaces with 1px hairlines (line) and mark emphasis with a heavier ink rule.
- **Do** honour reduced motion: all transitions drop to none.

### Don't:
- **Don't** use gradients, glass, glow or drop shadows for elevation.
- **Don't** convey a class or a state by colour alone.
- **Don't** set any text below 13px.
- **Don't** load a web font or any CDN asset; the page must work offline in the Docker image.
- **Don't** use teal or a class ink for "over threshold"; that is amber's job.
- **Don't** let any figure read as certainty: confidence above 99.95 % shows "> 99,9 %".
