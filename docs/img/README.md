# OpenAudit banner assets

Default artwork is **dark mode**: near-black canvas, white typography, gray accents only. Copy on the hero stays minimal: product name plus **two** subtitle lines (English then French), grounded in the Dislog / DMD energy-drift challenge wording from the README. Ports, pipelines, author names, and hex palettes belong in README body text—not on SVG heroes.

## When to use which

| Asset | Style | Best for |
|-------|--------|----------|
| [`banner.svg`](banner.svg) | **Default** — minimal dark hero | README hero, juror PDFs, print |
| [`social_preview.svg`](social_preview.svg) | **Default** — centered dark card | GitHub / Open Graph preview |
| [`banner_tech_temple.svg`](banner_tech_temple.svg) | **Deprecated** — ornate tech-temple (archived in repo) | Do not use in README hero; kept for history only |
| [`social_preview_tech_temple.svg`](social_preview_tech_temple.svg) | **Deprecated** — temple social variant | Do not use for OG tags |

## Rules

- Hero SVGs: **OpenAudit-HNS** plus two gray subtitles (EN primary `#a3a3a3`, FR secondary `#737373`), e.g. **Mission Control · Energy drift ranking** and **Mission Control · Classement des dérives énergétiques**. No overlapping panels, pipeline boxes, or metric claims on the image.
- Author credits stay in README prose ([ER-RAHOUTI Achraf](https://www.linkedin.com/in/achraf-errahouti/), [SOUBAI Zakaria](https://www.linkedin.com/in/soubai-zakaria/)).
- Do not add fake scores, rankings, or user counts to artwork.
- Grounded product context (Dislog / DMD energy drifts, calibrated scoring, HITL) stays in markdown—not banner clutter.

## Dimensions

All banners are **1280×640** SVG (scalable). Export to PNG at 1× or 2× only from these sources—do not rasterize with lossy compression for official docs.