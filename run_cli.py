"""CLI sans interface: entraîne, évalue, affiche top audits."""

from pathlib import Path

from src.data_gen import generate
from src.pipeline import baseline_predict, fit_ml, load_tables, metrics, predict_ml, top_audit_list

DATA_DIR = Path(__file__).resolve().parent / "data"


def main() -> None:
    if not (DATA_DIR / "energy_shifts_train.csv").exists():
        generate(DATA_DIR)
    train, evaluation = load_tables(DATA_DIR)
    pipe = fit_ml(train)
    pred, scores = predict_ml(pipe, evaluation)
    print("=== ML sur evaluation ===")
    print(metrics(evaluation["target"], pred)["report"])
    print("\n=== Top 10 audits ===")
    for row in top_audit_list(evaluation, scores, pred, "ml", top_n=10):
        print(f"{row.sample_id} {row.segment} score={row.risk_score} -> {row.prediction}")
    print("\n=== Baseline ===")
    base = baseline_predict(evaluation)
    print(metrics(evaluation["target"], base)["report"])


if __name__ == "__main__":
    main()