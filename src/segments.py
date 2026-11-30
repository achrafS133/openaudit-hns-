"""Audit load by line, using the notebook segment view.

For each fold in the retained-model OOF file, take the top 10%
(``cutoff_k`` of that fold, score descending, ``sample_id`` ascending) and
the share of each segment in that top versus its share of the fold. The
reported numbers are the mean of those fold shares. This is not the last
fold alone, and not one ranking of the pooled rows. The evaluation file
is not read.

A line is described as above its share of shifts only when
``part_du_top_10`` is greater than ``part_des_shifts``.
"""

from __future__ import annotations

import pandas as pd

from src.ranking import cutoff_k

TOP_FRACTION = 0.10


def segment_shares(oof: pd.DataFrame, fraction: float = TOP_FRACTION) -> pd.DataFrame:
    """Mean across folds of each line's share of the top fraction."""
    required = ["fold", "sample_id", "segment", "score", "y"]
    missing = [column for column in required if column not in oof.columns]
    if missing:
        raise ValueError(f"Missing column(s): {', '.join(missing)} in the OOF frame.")
    if oof.empty:
        raise ValueError("The OOF frame has no shifts.")
    mix_rows: list[pd.DataFrame] = []
    for _, part in oof.groupby("fold", sort=True):
        block = part.copy()
        block["segment"] = block["segment"].astype(str)
        k = cutoff_k(len(block), fraction)
        top = block.sort_values(["score", "sample_id"], ascending=[False, True]).head(k)
        segments = sorted(block["segment"].unique())
        mix_rows.append(
            pd.DataFrame(
                {
                    "part_du_top_10": top["segment"]
                    .value_counts(normalize=True)
                    .reindex(segments, fill_value=0.0),
                    "part_des_shifts": block["segment"]
                    .value_counts(normalize=True)
                    .reindex(segments, fill_value=0.0),
                    "precision_dans_le_top": top.groupby("segment")["y"].mean().reindex(segments),
                }
            )
        )
    view = pd.concat(mix_rows).groupby(level=0).mean().sort_index()
    view["ecart_de_part"] = view["part_du_top_10"] - view["part_des_shifts"]
    view.index.name = "segment"
    return view


def segment_reading(view: pd.DataFrame) -> str:
    """One sentence. 'au-dessus' is used only when the share gap is positive."""
    above: list[str] = []
    below: list[str] = []
    tied: list[str] = []
    for segment, row in view.sort_index().iterrows():
        gap = float(row["ecart_de_part"])
        text = (
            f"{segment} {float(row['part_du_top_10']):.3f} contre "
            f"{float(row['part_des_shifts']):.3f}"
        )
        if gap > 0.0:
            above.append(text)
        elif gap < 0.0:
            below.append(text)
        else:
            tied.append(text)
    pieces: list[str] = []
    if above:
        pieces.append("au-dessus de sa part de shifts (" + " ; ".join(above) + ")")
    if below:
        pieces.append("en dessous (" + " ; ".join(below) + ")")
    if tied:
        pieces.append("à égalité (" + " ; ".join(tied) + ")")
    if not pieces:
        return "Aucune ligne à comparer."
    return (
        "Moyenne des plis, part du top 10 % contre part des shifts : "
        + " ; ".join(pieces)
        + "."
    )
