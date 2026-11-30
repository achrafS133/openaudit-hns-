"""CLI sans interface : validation temporelle sur le train, puis top audits sur l'évaluation.

L'évaluation officielle n'a PAS de target : aucune métrique n'est calculée dessus.
"""

from pathlib import Path

import pandas as pd

from src.pipeline import baseline_predict, fit_ml, load_tables, metrics, predict_ml, top_audit_list

DATA_DIR = Path(__file__).resolve().parent / "data"
REQUIRED = ("energy_shifts_train.csv", "energy_shifts_evaluation.csv")
TEST_DAYS_SHARE = 0.2  # derniers 20 % des jours = futur simulé


def check_files() -> None:
    missing = [name for name in REQUIRED if not (DATA_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(
            f"Fichiers manquants dans {DATA_DIR} : {missing}. "
            "Exportez le CSV complet depuis Mission Control > Data Explorer. "
            "Aucune donnée n'est générée automatiquement."
        )


def temporal_split(train: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Passé / futur par jours entiers, sans mélange."""
    days = sorted(pd.to_datetime(train["observation_date"]).dt.normalize().unique())
    cut = days[int(len(days) * (1 - TEST_DAYS_SHARE))]
    dates = pd.to_datetime(train["observation_date"]).dt.normalize()
    return train[dates < cut].copy(), train[dates >= cut].copy()


def main() -> None:
    check_files()
    train, evaluation = load_tables(DATA_DIR)
    if "target" in evaluation.columns:
        raise ValueError("L'évaluation contient un target : fichier inattendu.")

    # 1) Métriques : uniquement sur le futur du train
    past, future = temporal_split(train)
    pipe_val = fit_ml(past)
    pred_val, _ = predict_ml(pipe_val, future)
    print(f"=== ML (validation temporelle : {len(past)} passé / {len(future)} futur) ===")
    print(metrics(future["target"], pred_val)["report"])
    print("\n=== Baseline (même futur) ===")
    print(metrics(future["target"], baseline_predict(future))["report"])

    # 2) Modèle final sur tout le train, appliqué à l'évaluation (pas de métrique)
    pipe = fit_ml(train)
    pred, scores = predict_ml(pipe, evaluation)
    print("\n=== Top 10 audits (évaluation, sans target) ===")
    for row in top_audit_list(evaluation, scores, pred, "ml", top_n=10):
        print(f"{row.sample_id} {row.segment} score={row.risk_score} -> {row.prediction}")


if __name__ == "__main__":
    main()