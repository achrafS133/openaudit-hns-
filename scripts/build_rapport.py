#!/usr/bin/env python3
"""Build docs/rapport/RAPPORT_OPENAUDIT.pdf — styled Mission Control layout."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "docs" / "rapport" / "RAPPORT_OPENAUDIT.md"
PDF = ROOT / "docs" / "rapport" / "RAPPORT_OPENAUDIT.pdf"
BASE = MD.parent
DOCS_IMG = ROOT / "docs" / "img"

# Mission Control palette
NAVY = (15, 39, 68)
BLUE = (31, 78, 121)
AMBER = (242, 180, 92)
BG_DARK = (10, 10, 11)
MUTED = (120, 120, 120)
WHITE = (255, 255, 255)

IMG_IN_MD = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
SVG_FALLBACK = {"architecture_dark.svg": "openaudit_architecture.png"}
ASSETS = ROOT / "docs" / "rapport" / "assets"
COVER_BG = ASSETS / "cover_bg.jpg"
# Cover layout (mm) — A4 210x297, everything centred on X = 105
PAGE_W = 210
PAGE_H = 297
CONTENT_W = 150
COVER_X0 = (PAGE_W - CONTENT_W) / 2
COVER_OVERLAY_ALPHA = 0.62
COVER_TITLE_Y = 38
COVER_TEAM_LABEL_Y = 182
COVER_CARD_W = 72
COVER_CARD_H = 88
COVER_CARD_GAP = 24
COVER_PHOTO = 32
COVER_QR = 22
COVER_FOOTER_Y = 282
REPO_URL = "https://github.com/achrafS133/openaudit-hns-"
REPO_QR = "qr_github.png"
COVER_REPO_Y = 105
COVER_LOGO_W = 96
HS_LOGOS = "hs_group_logos.png"
COVER_REPO_QR = 22

AUTHORS = (
    {
        "name": "ER-RAHOUTI Achraf",
        "role": "Ingénieur IA / données",
        "linkedin": "https://www.linkedin.com/in/achraf-errahouti/",
        "initials": "AR",
        "photo": "photo_achraf.png",
        "qr": "qr_achraf.png",
    },
    {
        "name": "SOUBAI Zakaria",
        "role": "Ingénieur process",
        "linkedin": "https://www.linkedin.com/in/soubai-zakaria/",
        "initials": "ZS",
        "photo": "photo_zakaria.png",
        "qr": "qr_zakaria.png",
    },
)

META_RE = re.compile(r"^(?:\*\*)?([^:]+):\s*(?:\*\*)?\s*(.+)\s*$")


def _pandoc_build() -> bool:
    if shutil.which("pandoc") is None:
        return False
    cmd = [
        "pandoc",
        str(MD),
        "-o",
        str(PDF),
        "--from",
        "markdown",
        "--pdf-engine=xelatex",
        "-V",
        "geometry:margin=2.2cm",
        "-V",
        "fontsize=11pt",
        "-V",
        "mainfont=DejaVu Sans",
        "--resource-path",
        f"{BASE};{ROOT / 'docs'}",
    ]
    try:
        subprocess.run(cmd, check=True, cwd=str(ROOT))
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False
    return PDF.is_file()


def _clean_prose(text: str) -> str:
    """Remove markdown decoration for print-ready French/English prose."""
    text = IMG_IN_MD.sub("", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"_([^_]+)_", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace(""", '"').replace(""", '"')
    text = text.replace("'", "'").replace("'", "'")
    text = text.replace("«", "").replace("»", "")
    text = text.replace("→", " - ")
    text = text.replace("·", " - ")
    text = re.sub(
        r"[0-9a-f]{40,}",
        lambda m: " ".join(m.group(0)[i : i + 32] for i in range(0, len(m.group(0)), 32)),
        text,
        flags=re.I,
    )
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _ensure_author_assets() -> None:
    """Generate QR codes and avatar PNGs if missing (optional Pillow+qrcode)."""
    ASSETS.mkdir(parents=True, exist_ok=True)
    try:
        import qrcode
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return
    repo_qr = ASSETS / REPO_QR
    if not repo_qr.is_file():
        qrcode.make(REPO_URL).save(repo_qr)
    for author in AUTHORS:
        qr_path = ASSETS / author["qr"]
        if not qr_path.is_file():
            qrcode.make(author["linkedin"]).save(qr_path)
        photo_path = ASSETS / author["photo"]
        if not photo_path.is_file():
            size = 256
            img = Image.new("RGB", (size, size), NAVY)
            draw = ImageDraw.Draw(img)
            draw.ellipse((8, 8, size - 8, size - 8), fill=BLUE)
            try:
                font = ImageFont.truetype("arial.ttf", 96)
            except OSError:
                font = ImageFont.load_default()
            initials = author["initials"]
            bbox = draw.textbbox((0, 0), initials, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.text(
                ((size - tw) / 2, (size - th) / 2 - 8),
                initials,
                fill=AMBER,
                font=font,
            )
            img.save(photo_path)


def _resolve_image(rel: str) -> Path | None:
    clean = rel.split("?")[0]
    name = Path(clean).name
    if name in SVG_FALLBACK:
        clean = str(Path(clean).parent / SVG_FALLBACK[name])
    path = (BASE / clean).resolve()
    if path.is_file():
        return path
    alt = (ROOT / "docs" / clean.removeprefix("../")).resolve()
    return alt if alt.is_file() else None


def _setup_fonts(pdf) -> str:
    win = Path("C:/Windows/Fonts")
    regular = win / "arial.ttf"
    if regular.is_file():
        pdf.add_font("Rapport", "", str(regular))
        bold = win / "arialbd.ttf"
        pdf.add_font("Rapport", "B", str(bold if bold.is_file() else regular))
        return "Rapport"
    return "Helvetica"


def _is_table_sep(row: list[str]) -> bool:
    return all(re.fullmatch(r"[-:\s]+", c or "") for c in row)


class RapportPDF:
    """fpdf2 wrapper with Mission Control styling."""

    def __init__(self) -> None:
        from fpdf import FPDF

        self.pdf = FPDF()
        self.pdf.set_auto_page_break(auto=True, margin=18)
        self.font = _setup_fonts(self.pdf)
        self.w = self.pdf.epw

    def _y_guard(self, reserve: float = 40) -> None:
        if self.pdf.get_y() > 280 - reserve:
            self.pdf.add_page()
            self._draw_page_accent()

    def _draw_page_accent(self) -> None:
        self.pdf.set_fill_color(*NAVY)
        self.pdf.rect(0, 0, 210, 4, style="F")

    def _cover_background(self) -> None:
        p = self.pdf
        if COVER_BG.is_file():
            p.image(str(COVER_BG), x=0, y=0, w=PAGE_W, h=PAGE_H)
        else:
            p.set_fill_color(*BG_DARK)
            p.rect(0, 0, PAGE_W, PAGE_H, style="F")
        p.set_fill_color(*NAVY)
        with p.local_context(fill_opacity=COVER_OVERLAY_ALPHA):
            p.rect(0, 0, PAGE_W, PAGE_H, style="F")
        p.set_fill_color(*NAVY)
        p.rect(0, 0, PAGE_W, 5, style="F")
        p.set_fill_color(*AMBER)
        p.rect(0, PAGE_H - 5, PAGE_W, 5, style="F")

    def _centered_text(self, y: float, text: str, size: float, color: tuple[int, ...], lh: float) -> float:
        """Centred multi-line text in the content column; returns next y."""
        p = self.pdf
        p.set_xy(COVER_X0, y)
        p.set_text_color(*color)
        p.set_font(self.font, size=size)
        p.multi_cell(CONTENT_W, lh, _clean_prose(text), align="C")
        return p.get_y()

    def _centered_hrule(self, y: float, width: float = 40) -> None:
        p = self.pdf
        p.set_draw_color(*AMBER)
        p.set_line_width(0.6)
        x = (PAGE_W - width) / 2
        p.line(x, y, x + width, y)

    def _author_card(self, x: float, y: float, author: dict) -> None:
        p = self.pdf
        photo = ASSETS / author["photo"]
        qr = ASSETS / author["qr"]
        p.set_fill_color(*NAVY)
        with p.local_context(fill_opacity=0.78):
            p.rect(x, y, COVER_CARD_W, COVER_CARD_H, style="F")
        p.set_draw_color(*AMBER)
        p.set_line_width(0.3)
        p.rect(x, y, COVER_CARD_W, COVER_CARD_H, style="D")
        pad = 6
        cy = y + pad
        px = x + (COVER_CARD_W - COVER_PHOTO) / 2
        if photo.is_file():
            p.image(str(photo), x=px, y=cy, w=COVER_PHOTO, h=COVER_PHOTO)
        else:
            p.set_fill_color(*BLUE)
            p.ellipse(px, cy, COVER_PHOTO, COVER_PHOTO, style="F")
        cy += COVER_PHOTO + 4
        p.set_xy(x, cy)
        p.set_text_color(*WHITE)
        p.set_font(self.font, size=10)
        p.multi_cell(COVER_CARD_W, 5, author["name"], align="C")
        cy = p.get_y()
        p.set_xy(x, cy)
        p.set_text_color(190, 190, 190)
        p.set_font(self.font, size=8.5)
        p.multi_cell(COVER_CARD_W, 4.2, author["role"], align="C")
        cy = p.get_y() + 3
        if qr.is_file():
            qx = x + (COVER_CARD_W - COVER_QR) / 2
            p.image(str(qr), x=qx, y=cy, w=COVER_QR, h=COVER_QR)
        cy += COVER_QR + 1.5
        p.set_xy(x, cy)
        p.set_text_color(*AMBER)
        p.set_font(self.font, size=7.5)
        p.multi_cell(COVER_CARD_W, 3.5, "LinkedIn", align="C")

    def _logo_and_repo_row(self, y: float) -> None:
        """H&S Group logo grid centred, repository QR code centred below it."""
        p = self.pdf
        logo_w = COVER_LOGO_W
        logo_h = logo_w * 326 / 751
        logo = ASSETS / HS_LOGOS
        if logo.is_file():
            p.image(str(logo), x=(PAGE_W - logo_w) / 2, y=y, w=logo_w, h=logo_h)
        qr_y = y + logo_h + 3
        qr = ASSETS / REPO_QR
        if qr.is_file():
            p.image(str(qr), x=(PAGE_W - COVER_REPO_QR) / 2, y=qr_y, w=COVER_REPO_QR, h=COVER_REPO_QR)
        cap_w = 70
        p.set_xy((PAGE_W - cap_w) / 2, qr_y + COVER_REPO_QR + 1.5)
        p.set_text_color(*AMBER)
        p.set_font(self.font, size=7)
        p.multi_cell(cap_w, 3.6, "Scanner pour ouvrir le dépôt", align="C")

    def cover(self, meta: dict[str, str]) -> None:
        p = self.pdf
        p.set_auto_page_break(False)
        p.add_page()
        self._cover_background()

        y = float(COVER_TITLE_Y)
        y = self._centered_text(y, "OpenAudit-HNS", 26, WHITE, 11)
        y = self._centered_text(
            y + 2, "Mission Control - Classement des dérives énergétiques", 12, AMBER, 6
        )
        y += 4
        self._centered_hrule(y)
        y += 8
        title = meta.get("title") or ""
        if title:
            y = self._centered_text(y, title, 11, WHITE, 5.5)
        y = self._centered_text(
            y + 5,
            "Un modèle calibré classe les dérives énergétiques par priorité d'audit. "
            "Un agent explique chaque résultat avec des outils déterministes : "
            "le LLM rédige, il ne calcule rien.",
            10.5,
            (230, 230, 230),
            5.8,
        )
        date = meta.get("date") or "28 novembre 2026"
        date_short = date.split("(")[0].strip()
        self._centered_text(y + 5, f"{date_short} · LA BASE, Casablanca", 9.5, (200, 200, 200), 5)

        self._logo_and_repo_row(COVER_REPO_Y)

        self._centered_text(COVER_TEAM_LABEL_Y, "Équipe projet", 12, AMBER, 6)
        row_w = 2 * COVER_CARD_W + COVER_CARD_GAP
        x_left = (PAGE_W - row_w) / 2
        x_right = x_left + COVER_CARD_W + COVER_CARD_GAP
        team_y = COVER_TEAM_LABEL_Y + 9
        self._author_card(x_left, team_y, AUTHORS[0])
        self._author_card(x_right, team_y, AUTHORS[1])

        self._centered_text(
            COVER_FOOTER_Y,
            "H&S AI Talent Challenge · Dislog / DMD · Binôme 2026",
            8.5,
            (210, 210, 210),
            4,
        )
        p.set_auto_page_break(auto=True, margin=18)

    def body_start(self) -> None:
        self.pdf.add_page()
        self.pdf.set_text_color(30, 30, 30)
        self._draw_page_accent()

    def h2(self, title: str) -> None:
        self._y_guard(20)
        p = self.pdf
        p.set_fill_color(*NAVY)
        p.set_text_color(*WHITE)
        p.set_font(self.font, size=13)
        p.set_x(p.l_margin)
        p.cell(self.w, 9, _clean_prose(title), fill=True)
        p.ln(11)
        p.set_text_color(30, 30, 30)
        p.set_font(self.font, size=11)

    def h3(self, title: str) -> None:
        self._y_guard(30)
        p = self.pdf
        p.set_text_color(*BLUE)
        p.set_font(self.font, size=12)
        p.set_x(p.l_margin)
        p.multi_cell(self.w, 6, _clean_prose(title))
        p.set_draw_color(*AMBER)
        y = p.get_y()
        p.line(p.l_margin, y, p.l_margin + 40, y)
        p.ln(3)
        p.set_text_color(30, 30, 30)
        p.set_font(self.font, size=11)

    def paragraph(self, text: str) -> None:
        text = _clean_prose(text)
        if not text:
            return
        self._y_guard()
        p = self.pdf
        p.set_x(p.l_margin)
        p.multi_cell(self.w, 5.5, text)
        p.ln(2)

    def caption(self, text: str) -> None:
        text = _clean_prose(text)
        if not text:
            return
        self._y_guard()
        p = self.pdf
        p.set_text_color(*MUTED)
        p.set_font(self.font, size=9)
        p.set_x(p.l_margin)
        p.multi_cell(self.w, 4.5, text)
        p.set_text_color(30, 30, 30)
        p.set_font(self.font, size=11)
        p.ln(2)

    def bullet(self, text: str) -> None:
        text = _clean_prose(text)
        if not text:
            return
        self._y_guard()
        p = self.pdf
        p.set_x(p.l_margin)
        p.set_text_color(*BLUE)
        p.cell(5, 5, chr(8226))
        p.set_text_color(30, 30, 30)
        p.multi_cell(self.w - 5, 5.5, text)
        p.ln(1)

    def figure(self, rel: str, caption: str = "", width: float = 170) -> None:
        path = _resolve_image(rel)
        if path is None or path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            self.caption(caption or "Figure non disponible")
            return
        self._y_guard(90)
        p = self.pdf
        from PIL import Image

        try:
            with Image.open(path) as im:
                iw, ih = im.size
        except OSError:
            self.caption(caption)
            return
        max_h = 150.0
        w_eff = min(width, max_h * iw / ih)
        h_eff = w_eff * ih / iw
        if p.get_y() + h_eff > 280:
            p.add_page()
            self._draw_page_accent()
        p.set_x((210 - w_eff) / 2)
        try:
            p.image(str(path), w=w_eff)
        except Exception:
            self.caption(caption)
            return
        p.ln(2)
        if caption:
            clean = _clean_prose(caption)
            if clean:
                p.set_text_color(*MUTED)
                p.set_font(self.font, size=9)
                p.set_x(p.l_margin)
                p.multi_cell(self.w, 4.5, clean)
                p.set_text_color(30, 30, 30)
                p.set_font(self.font, size=11)
        p.set_x(p.l_margin)

    def _wrap(self, text: str, width: float) -> list[str]:
        """Greedy word wrap; very long tokens (paths, hashes) are split by characters."""
        p = self.pdf
        out: list[str] = []
        for para in (text or "").split("\n"):
            words = para.split()
            if not words:
                out.append("")
                continue
            cur = ""
            for word in words:
                pieces: list[str] = []
                while p.get_string_width(word) > width and len(word) > 1:
                    k = len(word)
                    while k > 1 and p.get_string_width(word[:k]) > width:
                        k -= 1
                    pieces.append(word[:k])
                    word = word[k:]
                pieces.append(word)
                for piece in pieces:
                    cand = piece if not cur else f"{cur} {piece}"
                    if p.get_string_width(cand) <= width:
                        cur = cand
                    else:
                        out.append(cur)
                        cur = piece
            out.append(cur)
        return out

    def _table_row(self, cells: list[str], widths: list[float], header: bool = False) -> None:
        """One table row with wrapped text; row height follows the longest cell."""
        p = self.pdf
        lh, pad = 4.6, 1.6
        wrapped = [self._wrap(c, w - 2 * pad) for c, w in zip(cells, widths)]
        h = max(len(lines) for lines in wrapped) * lh + 2 * pad
        if p.get_y() + h > PAGE_H - 20:
            p.add_page()
            self._draw_page_accent()
        y0 = p.get_y()
        x = p.l_margin
        if header:
            p.set_fill_color(*NAVY)
            p.set_text_color(*WHITE)
        else:
            p.set_fill_color(255, 255, 255)
            p.set_text_color(30, 30, 30)
        p.set_draw_color(*AMBER)
        p.set_line_width(0.2)
        for lines, w in zip(wrapped, widths):
            p.rect(x, y0, w, h, style="DF")
            for i, line in enumerate(lines):
                p.set_xy(x + pad, y0 + pad + i * lh)
                p.cell(w - 2 * pad, lh, line, align="C" if header else "L")
            x += w
        p.set_xy(p.l_margin, y0 + h)
        p.set_text_color(30, 30, 30)

    def table(self, rows: list[list[str]]) -> None:
        if len(rows) < 1:
            return
        body = [r for r in rows if not _is_table_sep(r)]
        if not body:
            return
        headers = [_clean_prose(c) for c in body[0]]
        ncol = len(headers)
        col_w = self.w / ncol
        self._y_guard(25)

        def row_img(cells: list[str]) -> tuple[list[str], list[tuple[str, str]]]:
            imgs: list[tuple[str, str]] = []
            clean_cells = []
            for c in cells:
                m = IMG_IN_MD.search(c)
                if m:
                    imgs.append((m.group(2), _clean_prose(m.group(1) or "")))
                    clean_cells.append(_clean_prose(IMG_IN_MD.sub("", c)))
                else:
                    clean_cells.append(_clean_prose(c))
            return clean_cells, imgs

        p = self.pdf
        widths = [self.w / ncol] * ncol
        p.set_font(self.font, size=9.5)
        self._table_row(headers, widths, header=True)
        for row in body[1:]:
            cells, imgs = row_img(row)
            if imgs and len(imgs) == 1 and ncol == 2:
                self.paragraph(cells[0])
                self.figure(imgs[0][0], imgs[0][1] or cells[0], width=165)
                continue
            self._table_row(list(cells[:ncol]) + [""] * (ncol - len(cells[:ncol])), widths)
            for rel, cap in imgs:
                self.figure(rel, cap, width=155)
        p.set_xy(p.l_margin, p.get_y() + 3)


def _parse_cover_meta(lines: list[str]) -> dict[str, str]:
    key_map = {
        "Titre": "title",
        "Contexte": "context",
        "Auteurs": "authors",
        "Dépôt": "repo",
        "Date du document": "date",
    }
    meta: dict[str, str] = {}
    for line in lines[:15]:
        stripped = line.strip()
        if stripped.startswith("# ") and "OpenAudit" in stripped:
            continue
        m = META_RE.match(stripped)
        if m:
            label, value = m.group(1).strip(), m.group(2).strip()
            if label in key_map:
                meta[key_map[label]] = value
    if "title" not in meta:
        meta["title"] = "Détecter et classer les dérives énergétiques pour prioriser les audits terrain"
    return meta


def _fpdf_build() -> None:
    _ensure_author_assets()
    lines = MD.read_text(encoding="utf-8").splitlines()
    r = RapportPDF()
    r.cover(_parse_cover_meta(lines))
    r.body_start()

    i = 0
    skip_until_body = True
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        if skip_until_body:
            if stripped.startswith("## ") and "Résumé" in stripped:
                skip_until_body = False
            i += 1
            continue

        if stripped == "---":
            i += 1
            continue
        if re.match(r"^## Table des matières", stripped):
            while i < len(lines) and not (lines[i].startswith("## ") and "1." in lines[i]):
                i += 1
            continue
        if re.match(r"^\d+\.\s+\[", stripped):
            i += 1
            continue

        m_img = IMG_IN_MD.search(raw)
        if m_img and stripped.startswith("!["):
            r.figure(m_img.group(2), _clean_prose(m_img.group(1)))
            i += 1
            continue

        if stripped.startswith("|"):
            table_rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                table_rows.append(cells)
                i += 1
            r.table(table_rows)
            continue

        if stripped.startswith("```"):
            i += 1
            code: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            if code:
                r.paragraph(" ".join(code))
            i += 1
            continue

        if stripped.startswith("## "):
            r.h2(stripped[3:])
            i += 1
            continue
        if stripped.startswith("### "):
            r.h3(stripped[4:])
            i += 1
            continue
        if stripped.startswith("# "):
            i += 1
            continue
        if stripped.startswith("- "):
            r.bullet(stripped[2:])
            i += 1
            continue
        if re.match(r"^\d+\.\s+", stripped):
            r.bullet(re.sub(r"^\d+\.\s+", "", stripped))
            i += 1
            continue
        if stripped.startswith("*(") and ")*" in stripped:
            r.caption(stripped.strip("*()"))
            i += 1
            continue
        if stripped.startswith("*") and stripped.endswith("*"):
            r.caption(stripped.strip("*"))
            i += 1
            continue
        if not stripped:
            i += 1
            continue

        if "**" in raw or "`" in raw:
            r.paragraph(raw)
        else:
            r.paragraph(stripped)
        i += 1

    r.pdf.output(str(PDF))


def main() -> int:
    parser = argparse.ArgumentParser(description="Build OpenAudit rapport PDF")
    parser.add_argument("--fpdf-only", action="store_true", help="Skip Pandoc, use fpdf2")
    args = parser.parse_args()
    if not MD.is_file():
        print(f"Missing {MD}", file=sys.stderr)
        return 1
    PDF.parent.mkdir(parents=True, exist_ok=True)
    if not args.fpdf_only and _pandoc_build():
        print(f"Wrote {PDF} (pandoc)")
        return 0
    try:
        _fpdf_build()
    except ImportError:
        print("Install fpdf2: pip install -r requirements.txt", file=sys.stderr)
        return 1
    print(f"Wrote {PDF} (fpdf2)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())