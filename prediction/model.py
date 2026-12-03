from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd


MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "artifacts"
    / "selected_podium_model.joblib"
)


@lru_cache(maxsize=1)
def load_podium_model() -> dict:
    return joblib.load(MODEL_PATH)


def predict_podium(features: dict) -> dict:
    saved = load_podium_model()
    feature_names = saved["features"]

    missing = [
        name for name in feature_names
        if name not in features
        or pd.isna(features[name])
        or str(features[name]).strip() == ""
    ]
    if missing:
        raise ValueError(f"Missing pre-race features: {', '.join(missing)}")

    row = pd.DataFrame(
        [{name: features[name] for name in feature_names}],
        columns=feature_names,
    )

    # Match the input types used by the fitted Milestone 1 pipeline.
    row["circuit_category"] = row["circuit_category"].astype(str)
    for name in feature_names:
        if name != "circuit_category":
            row[name] = pd.to_numeric(row[name], errors="raise")

    pipeline = saved["pipeline"]
    podium_index = list(pipeline.classes_).index(1)
    probability = float(pipeline.predict_proba(row)[0, podium_index])
    threshold = float(saved["threshold"])

    return {
        "probability": probability,
        "threshold": threshold,
        "predicted_class": "Podium" if probability >= threshold else "Non-podium",
    }