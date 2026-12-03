import pandas as pd

from .model import load_podium_model, predict_podium

def load_historical_features(driver_id: int, race_id: int, table_path: str) -> dict:
    feature_names = load_podium_model()["features"]
    table = pd.read_csv(
        table_path,
        usecols=["driverId", "raceId", *feature_names],
        dtype={"circuit_category": str},
    )

    rows = table.loc[
        (table["driverId"] == driver_id) & (table["raceId"] == race_id),
        feature_names,
    ]

    if rows.empty:
        raise ValueError(f"No feature row for driver {driver_id}, race {race_id}.")
    if len(rows) > 1:
        raise ValueError(f"Multiple feature rows for driver {driver_id}, race {race_id}.")

    return rows.iloc[0].to_dict()

def predict_historical_podium(
    driver_id: int, race_id: int, table_path: str
) -> dict:
    features = load_historical_features(driver_id, race_id, table_path)
    return predict_podium(features)