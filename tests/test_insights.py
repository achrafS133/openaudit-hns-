"""Stage 2 checks: NDCG, capacity, contributions, and segment share.

No server and no network. The evaluation file is not used to score a metric.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from agent.explain import contributions
from src.capacity import capacity_at, capacity_curve, metrics_for_audit_count
from src.ranking import cutoff_k, ndcg_at
from src.segments import segment_reading, segment_shares
from src.shift_explain import explain_ranked_head

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission.csv"
EVALUATION = ROOT / "data" / "raw" / "energy_shifts_evaluation.csv"
OOF = ROOT / "reports" / "oof_predictions.csv"
FLAT = ROOT / "reports" / "cv_metrics_flat.csv"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# region agent log
_DEBUG_LOG = ROOT / ".cursor" / "debug-63d6a9.log"


def _agent_log(hypothesis_id: str, message: str, data: dict) -> None:
    _DEBUG_LOG.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "sessionId": "63d6a9",
        "runId": "post-fix",
        "hypothesisId": hypothesis_id,
        "location": "tests/test_insights.py:test_protected_bytes_unchanged",
        "message": message,
        "data": data,
        "timestamp": int(time.time() * 1000),
    }
    with _DEBUG_LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload) + "\n")


def _git_head_sha256(relpath: str) -> tuple[str | None, int | None]:
    try:
        blob = subprocess.check_output(["git", "show", f"HEAD:{relpath}"], cwd=ROOT)
    except subprocess.CalledProcessError:
        return None, None
    return hashlib.sha256(blob).hexdigest(), len(blob)


def _skip_worktree_flags() -> dict[str, bool]:
    out = subprocess.check_output(
        ["git", "ls-files", "-v", "submission.csv", "cv_metrics.csv"],
        cwd=ROOT,
        text=True,
    )
    flags: dict[str, bool] = {}
    for line in out.splitlines():
        if len(line) < 3:
            continue
        tag, name = line[0], line[2:].strip()
        flags[name] = tag.lower() in {"h", "s"}
    return flags


# endregion


def test_protected_bytes_unchanged() -> None:
    skip = _skip_worktree_flags()
    sub_wt = _sha256(SUBMISSION)
    sub_head, sub_head_len = _git_head_sha256("submission.csv")
    cv_path = ROOT / "cv_metrics.csv"
    cv_wt = _sha256(cv_path)
    cv_head, cv_head_len = _git_head_sha256("cv_metrics.csv")
    _agent_log(
        "H1",
        "working tree vs HEAD bytes (skip-worktree can hide index drift)",
        {
            "submission_wt_sha256": sub_wt,
            "submission_head_sha256": sub_head,
            "submission_head_len": sub_head_len,
            "submission_skip_worktree": skip.get("submission.csv"),
            "cv_metrics_wt_sha256": cv_wt,
            "cv_metrics_head_sha256": cv_head,
            "cv_metrics_head_len": cv_head_len,
            "cv_metrics_skip_worktree": skip.get("cv_metrics.csv"),
        },
    )
    assert sub_wt == "656b232ac7ddf2adcb502307e5053d9e477bec3bd34321e793f5daa76bab8842"
    assert _sha256(ROOT / "cv_metrics.csv") == "f6e1f9ca67d29f73a0fab89527ba1c89e975726220a723fae5ce307444bfd7f3"
    assert (
        _sha256(ROOT / "data" / "raw" / "energy_shifts_train.csv")
        == "30f318e5902091bf4105651524f926c251f2f21d0e94a96009f309b820a536fe"
    )
    assert _sha256(EVALUATION) == "a132faa43b1fff2e33769b8141a11eba41b808ddae651aafa207d454c4bef407"


def test_ndcg_hand_example() -> None:
    """NDCG on three rows at fraction 1.

    Score order is already the row order, so relevance is [0, 0, 1].
    Graded gain is 2^rel - 1. Discount at 1-based rank i is log2(i + 1).
    DCG = 0/log2(2) + 0/log2(3) + 1/log2(4) = 1/2.
    Ideal order is [1, 0, 0], so IDCG = 1/log2(2) = 1.
    NDCG = (1/2) / 1 = 1/2.
    k = max(1, round(3 * 1)) = 3, the same cutoff as precision.
    """
    relevance = np.array([0, 0, 1])
    scores = np.array([0.9, 0.8, 0.1])
    assert cutoff_k(3, 1.0) == 3
    assert ndcg_at(relevance, scores, 1.0) == 1 / 2


def test_ndcg_perfect_and_empty_ideal() -> None:
    perfect = ndcg_at(np.array([1, 0, 0]), np.array([0.9, 0.2, 0.1]), 1.0)
    assert perfect == 1.0
    assert ndcg_at(np.array([0, 0, 0]), np.array([0.3, 0.2, 0.1]), 1.0) == 0.0


def test_ndcg_cutoff_matches_precision_population() -> None:
    """Flipping a label outside the top k leaves NDCG unchanged when IDCG still fills k."""
    relevance = np.array([1, 0, 1, 0, 0, 1, 0, 0, 1, 0])
    scores = np.array([0.1, 0.2, 0.9, 0.3, 0.4, 0.05, 0.7, 0.6, 0.8, 0.01])
    assert cutoff_k(10, 0.20) == 2
    original = ndcg_at(relevance, scores, 0.20)
    outside = relevance.copy()
    outside[0] = 0
    assert ndcg_at(outside, scores, 0.20) == original
    inside = relevance.copy()
    inside[2] = 0
    assert ndcg_at(inside, scores, 0.20) != original


def test_cutoff_uses_python_round() -> None:
    assert cutoff_k(10, 0.05) == 1
    assert cutoff_k(30, 0.05) == 2


def test_flat_file_appends_ndcg_for_three_models() -> None:
    flat = pd.read_csv(FLAT)
    ndcg = flat[flat["metric"].astype(str).str.startswith("ndcg@")]
    assert set(ndcg["metric"]) == {"ndcg@5", "ndcg@10", "ndcg@20"}
    assert set(ndcg["model"]) >= {"dummy", "rule_baseline", "logistique_calibree", "hist_gradient_boosting"}
    assert "ndcg" not in (ROOT / "cv_metrics.csv").read_text(encoding="utf-8")
    retained = flat[flat["model"] == "logistique_calibree"]
    assert set(retained["metric"]).issuperset({"ndcg@5", "ndcg@10", "ndcg@20", "precision@k15"})


def test_retained_ndcg_matches_oof_file() -> None:
    oof = pd.read_csv(OOF)
    flat = pd.read_csv(FLAT)
    for fraction, name in ((0.05, "ndcg@5"), (0.10, "ndcg@10"), (0.20, "ndcg@20")):
        values = [
            ndcg_at(part["y"].to_numpy(), part["score"].to_numpy(), fraction)
            for _, part in oof.groupby("fold")
        ]
        row = flat[(flat["model"] == "logistique_calibree") & (flat["metric"] == name)].iloc[0]
        assert float(row["mean"]) == pytest.approx(float(np.mean(values)))
        assert float(row["std"]) == pytest.approx(float(np.std(values, ddof=1)))


def test_capacity_hand_example() -> None:
    """Four shifts, budget 25%.

    The highest score is the only positive, so k = max(1, round(4 * 0.25)) = 1.
    Precision = 1/1, recall = 1/1, lift = 1 / (1/4) = 4.
    Random baseline: precision = 1/4, recall = 1/4, lift = 1.
    """
    frame = pd.DataFrame({"score": [0.9, 0.1, 0.2, 0.3], "y": [1, 0, 0, 0]})
    point = capacity_at(frame, 0.25)
    assert point["k"] == 1.0
    assert point["precision"] == 1.0
    assert point["recall"] == 1.0
    assert point["lift"] == 4.0
    assert point["baseline_precision"] == 1 / 4
    assert point["baseline_recall"] == 1 / 4
    assert point["baseline_lift"] == 1.0


def test_capacity_zero_budget_and_cap() -> None:
    frame = pd.DataFrame({"score": [0.2, 0.8], "y": [0, 1]})
    zero = capacity_at(frame, 0.0)
    assert zero["k"] == 0.0
    assert zero["baseline_recall"] == 0.0
    assert zero["baseline_lift"] == 1.0
    full = capacity_at(frame, 3.0)
    assert full["percent"] == 1.0
    assert full["k"] == 2.0
    assert full["baseline_recall"] == 1.0


def test_slider_count_matches_curve_without_a_server() -> None:
    """150 audits / 1500 OOF rows = 10%. The table the app shows is this dict."""
    oof = pd.read_csv(OOF)
    point = metrics_for_audit_count(oof, 150)
    assert point["denominator"] == float(len(oof)) == 1500.0
    assert point["percent"] == 0.1
    assert point["k"] == 150.0
    assert point["precision"] == pytest.approx(0.9933333333333333)
    assert point["recall"] == pytest.approx(0.21911764705882353)
    assert point["lift"] == pytest.approx(2.1911764705882355)
    assert point["baseline_precision"] == pytest.approx(0.4533333333333333)
    assert point["baseline_recall"] == 0.1
    assert point["baseline_lift"] == 1.0
    curve = capacity_curve(oof)
    row = curve.loc[curve["audits"] == 150].iloc[0]
    for key in (
        "precision",
        "recall",
        "lift",
        "baseline_precision",
        "baseline_recall",
        "baseline_lift",
    ):
        assert point[key] == row[key]


def test_contribution_is_coefficient_times_standardized_value() -> None:
    """consumption_gap_pct at raw 50, from the frozen JSON.

    ((50 - 38.75794444444444) / 22.62084420266755) * 1.642639209985936
    = 0.8163550878537998.
    The segment term is the frozen coefficient, not a standardized product.
    """
    params = json.loads((ROOT / "agent" / "logistic_params.json").read_text(encoding="utf-8"))
    row = {
        "segment": "ligne_A",
        "consumption_gap_pct": 50.0,
        "idle_time_pct": 30.0,
        "load_variability_pct": 40.0,
    }
    drivers = {item["feature"]: item["contribution"] for item in contributions(row, params)}
    expected = ((50.0 - params["mean"][0]) / params["scale"][0]) * params["coefficients"][
        "consumption_gap_pct"
    ]
    assert expected == pytest.approx(0.8163550878537998)
    assert drivers["consumption_gap_pct"] == expected
    assert drivers["segment"] == params["segment_coefficients"]["ligne_A"]


def test_ranked_head_keeps_submission_score() -> None:
    params = json.loads((ROOT / "agent" / "logistic_params.json").read_text(encoding="utf-8"))
    submission = pd.read_csv(SUBMISSION)
    features = pd.read_csv(EVALUATION)
    head = explain_ranked_head(submission, features, params, limit=3)
    assert [item["rank"] for item in head] == [1, 2, 3]
    for item in head:
        file_row = submission.loc[submission["sample_id"] == item["sample_id"]].iloc[0]
        assert item["score"] == float(file_row["score"])
        assert item["rank"] == int(file_row["rank"])
        assert {driver["feature"] for driver in item["contributions"]} == {
            "consumption_gap_pct",
            "idle_time_pct",
            "load_variability_pct",
            "segment",
        }


def test_ranked_head_refuses_a_missing_shift() -> None:
    params = json.loads((ROOT / "agent" / "logistic_params.json").read_text(encoding="utf-8"))
    submission = pd.DataFrame(
        {"sample_id": ["missing"], "score": [0.4], "rank": [1], "prediction": ["no"]}
    )
    features = pd.DataFrame(
        {
            "sample_id": ["other"],
            "segment": ["ligne_A"],
            "consumption_gap_pct": [1.0],
            "idle_time_pct": [1.0],
            "load_variability_pct": [1.0],
        }
    )
    with pytest.raises(ValueError, match="missing"):
        explain_ranked_head(submission, features, params, limit=1)


def test_segment_share_hand_example() -> None:
    """Two folds of 10. k = max(1, round(10 * 0.10)) = 1.

    Fold 1: 6 ligne_A and 4 ligne_B, top row ligne_B.
    Fold 2: 5 and 5, top row ligne_A.
    Mean top share is 1/2 for each line.
    Mean shift share is 0.55 for ligne_A and 0.45 for ligne_B.
    Only ligne_B is above its share of shifts.
    """
    rows = []
    for fold, segments, winner in (
        (1, ["ligne_A"] * 6 + ["ligne_B"] * 4, "ligne_B"),
        (2, ["ligne_A"] * 5 + ["ligne_B"] * 5, "ligne_A"),
    ):
        seen_winner = False
        for index, segment in enumerate(segments):
            score = float(index)
            if segment == winner and not seen_winner:
                score = 1000.0
                seen_winner = True
            rows.append(
                {
                    "fold": fold,
                    "sample_id": f"f{fold}-{index}",
                    "segment": segment,
                    "score": score,
                    "y": 1 if score == 1000.0 else 0,
                }
            )
    view = segment_shares(pd.DataFrame(rows))
    assert view.loc["ligne_A", "part_du_top_10"] == pytest.approx(0.5)
    assert view.loc["ligne_B", "part_du_top_10"] == pytest.approx(0.5)
    assert view.loc["ligne_A", "part_des_shifts"] == pytest.approx(0.55)
    assert view.loc["ligne_B", "part_des_shifts"] == pytest.approx(0.45)
    assert view.loc["ligne_A", "ecart_de_part"] == pytest.approx(-0.05)
    assert view.loc["ligne_B", "ecart_de_part"] == pytest.approx(0.05)
    reading = segment_reading(view)
    above = reading.split("en dessous")[0]
    assert "ligne_B" in above
    assert "ligne_A" not in above


def test_oof_segment_share_and_reading() -> None:
    """Notebook display, rounded to 3 decimals, from this OOF file.

    ligne_A 0.320 / 0.341, ligne_B 0.253 / 0.333, ligne_C 0.427 / 0.325.
    Only ligne_C is above its share of shifts.
    """
    view = segment_shares(pd.read_csv(OOF))
    assert round(float(view.loc["ligne_A", "part_du_top_10"]), 3) == 0.320
    assert round(float(view.loc["ligne_A", "part_des_shifts"]), 3) == 0.341
    assert round(float(view.loc["ligne_B", "part_du_top_10"]), 3) == 0.253
    assert round(float(view.loc["ligne_B", "part_des_shifts"]), 3) == 0.333
    assert round(float(view.loc["ligne_C", "part_du_top_10"]), 3) == 0.427
    assert round(float(view.loc["ligne_C", "part_des_shifts"]), 3) == 0.325
    assert float(view.loc["ligne_C", "ecart_de_part"]) > 0.0
    assert float(view.loc["ligne_A", "ecart_de_part"]) < 0.0
    assert float(view.loc["ligne_B", "ecart_de_part"]) < 0.0
    above = segment_reading(view).split("en dessous")[0]
    assert "ligne_C" in above
    assert "ligne_A" not in above
    assert "ligne_B" not in above


def test_app_copy_and_playbook_banner() -> None:
    app_source = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "audits per day" in app_source
    assert "cross-validated on past data, not on the evaluation set" in app_source
    assert "metrics_for_audit_count" in app_source
    assert "explain_ranked_head" in app_source
    assert "load_params" in app_source
    assert "export_logistic_params" not in app_source
    assert 'evaluation["target"]' not in app_source
    assert "src.pipeline" not in app_source
    playbook = (ROOT / "docs" / "AUDIT_PLAYBOOK.md").read_text(encoding="utf-8")
    assert playbook.splitlines()[0] == (
        "DRAFT: domain heuristics to validate with SOUBAI Zakaria. Not model output."
    )
    for signal in ("consumption_gap_pct", "idle_time_pct", "load_variability_pct"):
        assert signal in playbook
