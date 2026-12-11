# OpenAudit banner assets

Default artwork is **dark mode**: near-black canvas, white typography, gray accents only. Copy on the hero stays minimal: product name plus **two** subtitle lines (English then French), grounded in the Dislog / DMD energy-drift challenge wording from the README. Ports, pipelines, author names, and hex palettes belong in README body text—not on SVG heroes.

## When to use which

| Asset | Style | Best for |
|-------|--------|----------|
| [`banner.svg`](banner.svg) | **Default** — minimal dark hero | README hero, juror PDFs, print |
| [`social_preview.svg`](social_preview.svg) | **Default** — centered dark card | GitHub / Open Graph preview |
| [`architecture_dark.svg`](architecture_dark.svg) | **Default** — minimal dark architecture figure (near-black, white text, gray edges) matching the hero. Flow: train/eval CSVs → TimeSeriesSplit → calibrated logistic → submission.csv → app 8501 / agent 8502 / scripts/run_cli.py → human | README Architecture section |
| [`realtime_perspective_light.svg`](realtime_perspective_light.svg) | **Default (perspective)** — light mode figure. Illustrations: Kafka, Medallion bronze/silver/gold, GitHub Actions CI, `src/model.py`, MLflow, Power BI, Streamlit 8501 / agent 8502 → HITL. Not shipped. Mermaid `docs/architecture/diagrams/realtime-perspective.mmd` | README + `docs/product/PERSPECTIVE.md` |
| [`realtime_perspective_dark.svg`](realtime_perspective_dark.svg) | **Alternate** — dark minimal figure (legacy generic queue flow) | Archive / comparison |
| [`openaudit_architecture.png`](openaudit_architecture.png) | Navy/amber Eraser render (`#1f4e79`, `#c47b2b`) | Alternate / reference; linked from README |
| [`archive/banner_tech_temple.svg`](archive/banner_tech_temple.svg) | **Deprecated** — ornate tech-temple (navy/orange, Drift Radar) | History only; never use in README hero or OG |
| [`archive/social_preview_tech_temple.svg`](archive/social_preview_tech_temple.svg) | **Deprecated** — temple social variant | History only; do not use for OG tags |

## Rules

- Hero SVGs: **OpenAudit-HNS** plus two gray subtitles (EN primary `#a3a3a3`, FR secondary `#737373`), e.g. **Mission Control · Energy drift ranking** and **Mission Control · Classement des dérives énergétiques**. No overlapping panels, pipeline boxes, or metric claims on the image.
- Author credits stay in README prose ([ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/), [SOUBAI Zakaria](https://www.linkedin.com/in/soubai-zakaria/)).
- Do not add fake scores, rankings, or user counts to artwork.
- Grounded product context (Dislog / DMD energy drifts, calibrated scoring, HITL) stays in markdown—not banner clutter.

## App screenshots (Streamlit)

Captured with `make screenshots` (`scripts/capture_screenshots.py`, Playwright Chromium, viewport 1440×900 @2×). Commit the PNGs under this folder; CI checks existence and minimum width via `tests/test_readme_screenshots.py`.

| File | Port / page |
|------|-------------|
| `app-ranking.png` | 8501 · tab Classement |
| `app-drivers.png` | 8501 · Explications |
| `app-capacity.png` | 8501 · Capacité |
| `app-lines.png` | 8501 · Lignes |
| `app-cv.png` | 8501 · CV |
| `app-manual.png` | 8501 · Test shift |
| `app-savings.png` | 8501 · Gains estimés |
| `agent-chat.png` | 8502 · agent dashboard |

## Dimensions

All banners are **1280×640** SVG (scalable). Export to PNG at 1× or 2× only from these sources—do not rasterize with lossy compression for official docs.

## GitHub README cache

If the README hero still shows the old navy/orange **OpenAudit · Drift Radar** art after `banner.svg` was updated on `main`, GitHub is usually serving a **cached render** of the same blob URL—not `banner_tech_temple` (now under `archive/`). The README hero uses `docs/img/banner.svg?v=2` to force a fresh Camo URL; bump `v=` when you replace the SVG again.

**Verify on GitHub**

1. Open the README on `main` and hard-refresh (Ctrl+F5).
2. Open the image in a new tab; the SVG should show **OpenAudit-HNS** on `#0a0a0b` with EN/FR gray subtitles only.
3. Raw file check: append `?v=1` (or any query) to the raw URL if the unadorned raw link still looks stale, e.g. `.../banner.svg?raw=1&v=1`.

GitHub repo **social preview** (link shares) is configured in repository settings, not from `social_preview.svg` unless you upload it there. `docs/img/social_preview.svg` matches the minimal dark hero for manual upload or docs.