"""Diagrams and graphs drawn only from tool results."""

from __future__ import annotations

import base64
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch

NAVY = "#1f4e79"
ACCENT = "#c47b2b"
TEAL = "#2f6f6a"


def _style(ax: plt.Axes, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)


def _flow_diagram() -> Figure:
    """How an audit decision is made. No measured numbers."""
    figure, ax = plt.subplots(figsize=(8.2, 2.2))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 2)
    ax.axis("off")
    steps = [
        (0.2, "Signaux\nécart, arrêt, charge"),
        (2.2, "Score\nde priorité"),
        (4.2, "Liste\nà auditer"),
        (6.2, "Décision\nhumaine"),
    ]
    for x, label in steps:
        patch = FancyBboxPatch(
            (x, 0.45),
            1.6,
            1.1,
            boxstyle="round,pad=0.08,rounding_size=0.15",
            facecolor="#e8eef5" if x < 6 else "#f8efe4",
            edgecolor=NAVY,
        )
        ax.add_patch(patch)
        ax.text(x + 0.8, 1.0, label, ha="center", va="center", fontsize=9, color="#142033")
    for x in (1.85, 3.85, 5.85):
        ax.annotate("", xy=(x + 0.3, 1.0), xytext=(x, 1.0), arrowprops={"arrowstyle": "->", "color": NAVY})
    ax.set_title("Parcours d'audit")
    figure.tight_layout()
    return figure


def _score_bars(rows: list[dict], title: str) -> Figure:
    labels = [row["sample_id"].replace("energy-loss-", "") for row in rows][::-1]
    scores = [float(row["score"]) for row in rows][::-1]
    figure, ax = plt.subplots(figsize=(7, max(2.4, 0.45 * len(rows) + 1)))
    ax.barh(labels, scores, color=NAVY)
    _style(ax, title, "Score de priorité", "Shift")
    ax.set_xlim(0, 1)
    figure.tight_layout()
    return figure


def _segment_bars(segments: list[dict]) -> Figure:
    names = [item["segment"].replace("ligne_", "") for item in segments]
    figure, ax = plt.subplots(figsize=(6.5, 3.4))
    positions = range(len(names))
    ax.bar([p - 0.18 for p in positions], [item["mean_score"] for item in segments], width=0.36, color=NAVY, label="Score moyen")
    ax.bar(
        [p + 0.18 for p in positions],
        [item["high_risk_share"] for item in segments],
        width=0.36,
        color=ACCENT,
        label="Part yes",
    )
    ax.set_xticks(list(positions), names)
    _style(ax, "Lignes : score moyen et part à risque", "Ligne", "Valeur (0 à 1)")
    ax.set_ylim(0, 1)
    ax.legend()
    figure.tight_layout()
    return figure


def _feature_bars(labels: list[str], values: list[float], title: str, xlabel: str) -> Figure:
    figure, ax = plt.subplots(figsize=(6.5, 3.2))
    ax.bar(labels, values, color=[NAVY, TEAL, ACCENT][: len(labels)])
    _style(ax, title, xlabel, "Valeur")
    figure.tight_layout()
    return figure


def figures_for(tool: str, result: dict) -> list[Figure]:
    """Build the graphs that match one tool result. Empty when the tool failed."""
    if not result or "error" in result:
        return []
    figures = [_flow_diagram()]
    rows = result.get("rows") or result.get("top_rows") or []
    if tool in {"top_k", "daily_audit_plan", "audit_dashboard"} and rows:
        scope = result.get("date") or "fenêtre complète"
        figures.append(_score_bars(rows, f"Priorité des shifts — {scope}"))
    if tool == "compare_segments" and result.get("segments"):
        figures.append(_segment_bars(result["segments"]))
    if tool == "audit_dashboard" and result.get("segments"):
        figures.append(_segment_bars(result["segments"]))
    if tool == "segment_summary":
        figures.append(
            _feature_bars(
                ["Écart", "Arrêt", "Variabilité"],
                [
                    float(result["mean_consumption_gap_pct"]),
                    float(result["mean_idle_time_pct"]),
                    float(result["mean_load_variability_pct"]),
                ],
                f"Signaux moyens — {result['segment']}",
                "Pourcentage moyen",
            )
        )
    if tool == "explain_row" and result.get("drivers"):
        drivers = result["drivers"]
        figures.append(
            _feature_bars(
                [item["feature"].replace("_pct", "").replace("_", " ") for item in drivers],
                [float(item["contribution"]) for item in drivers],
                f"Contribution au score — {result['sample_id']}",
                "Contribution (signe = sens du risque)",
            )
        )
    if tool == "compare_days":
        figures.append(
            _feature_bars(
                [str(result["date_a"]), str(result["date_b"])],
                [float(result["mean_score_a"]), float(result["mean_score_b"])],
                "Score moyen par jour",
                "Score",
            )
        )
    return figures


def png_bytes(figure: Figure) -> bytes:
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=120, bbox_inches="tight")
    plt.close(figure)
    return buffer.getvalue()


def images_for_report(payload: dict) -> list[tuple[str, bytes]]:
    """PNG charts for the HTML brief."""
    images: list[tuple[str, bytes]] = []
    for figure in figures_for("audit_dashboard", payload):
        title = figure.axes[0].get_title() if figure.axes else "Graphique"
        images.append((title, png_bytes(figure)))
    return images


def html_images(images: list[tuple[str, bytes]]) -> str:
    blocks = []
    for title, payload in images:
        encoded = base64.b64encode(payload).decode("ascii")
        blocks.append(
            f'<figure><figcaption>{title}</figcaption>'
            f'<img alt="{title}" src="data:image/png;base64,{encoded}"/></figure>'
        )
    return "\n".join(blocks)
