"""PDF audit quote. Numbers are copied from the tool payload."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

SCORE_MODEL = "logistique_calibree"

COLUMNS = (
    ("Modèle", 46),
    ("Ligne", 28),
    ("Temps", 32),
    ("Identifiant", 48),
    ("Score", 28),
    ("Rang", 18),
    ("Audit", 36),
)


def model_comparison(root: Path) -> list[dict]:
    """Mean validation metrics already stored in cv_metrics.csv. Empty if the file is absent."""
    path = root / "reports" / "cv_metrics.csv"
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines()[3:]:
        parts = line.split(",")
        if len(parts) < 14 or not parts[0].strip():
            continue
        rows.append(
            {
                "model": parts[0].strip(),
                "pr_auc": float(parts[3]),
                "precision_at_10": float(parts[13]),
            }
        )
    return rows


class _DevisPDF(FPDF):
    def header(self) -> None:
        if self.page_no() == 1:
            return
        self._columns()

    def footer(self) -> None:
        self.set_y(-10)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(80, 80, 80)
        self.cell(
            0,
            5,
            "Données synthétiques : les résultats ne mesurent pas une performance réelle. "
            "Décision finale : responsable d'audit.",
            align="C",
        )

    def _columns(self) -> None:
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(31, 78, 121)
        self.set_text_color(255, 255, 255)
        for label, width in COLUMNS:
            self.cell(width, 8, label, fill=True)
        self.ln(8)
        self.set_text_color(0, 0, 0)


def write_devis_pdf(payload: dict, path: Path) -> None:
    """Write one landscape PDF: model comparison, then one row per shift."""
    pdf = _DevisPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()
    pdf.set_fill_color(15, 39, 68)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "OpenAudit - Devis d'audit", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_text_color(21, 35, 56)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(
        0,
        6,
        f"Modèle des scores : {payload['score_model']}   |   lignes : {payload['count']}   |   "
        f"audit oui : {payload['audit_yes']}   |   audit non : {payload['audit_no']}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(
        0,
        5,
        "Les scores et les rangs sont lus dans submission.csv. "
        "Audit « demande » reprend ce que vous avez indiqué. "
        "Audit « submission » reprend la prédiction déjà enregistrée.",
    )
    pdf.ln(2)
    models = payload.get("models") or []
    if models:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, "Modèles", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_fill_color(31, 78, 121)
        pdf.set_text_color(255, 255, 255)
        for label, width in (("Modèle", 70), ("PR-AUC", 35), ("Précision@10", 40)):
            pdf.cell(width, 7, label, fill=True)
        pdf.ln(7)
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "", 9)
        for item in models:
            pdf.cell(70, 6, str(item["model"]), border=1)
            pdf.cell(35, 6, f"{float(item['pr_auc']):.4f}", border=1)
            pdf.cell(40, 6, f"{float(item['precision_at_10']):.4f}", border=1)
            pdf.ln(6)
        pdf.ln(3)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(21, 35, 56)
    pdf.cell(0, 7, "Lignes", new_x="LMARGIN", new_y="NEXT")
    pdf._columns()
    pdf.set_font("Helvetica", "", 8)
    for index, row in enumerate(payload["rows"]):
        if index % 2 == 0:
            pdf.set_fill_color(232, 239, 246)
        else:
            pdf.set_fill_color(255, 255, 255)
        values = (
            str(row["model"]),
            str(row["segment"]),
            str(row["observation_date"]),
            str(row["sample_id"]),
            f"{float(row['score']):.4f}",
            str(int(row["rank"])),
            f"{row['audit']} ({row['audit_source']})",
        )
        for value, (_, width) in zip(values, COLUMNS):
            pdf.cell(width, 6, value, border=1, fill=True)
        pdf.ln(6)
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(path))
