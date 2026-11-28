import re
from .entities import extract_circuit


def classify_intent(question: str) -> str:
    text = " ".join(question.casefold().split())

    # Check prediction first because historical questions also use "podium".
    asks_for_prediction = re.search(
        r"\b(predict|prediction|chances|probability|will)\b", text
    )
    mentions_race_or_podium = re.search(r"\b(podium|grand prix)\b", text)
    if asks_for_prediction and mentions_race_or_podium:
        return "podium_prediction"

    if re.search(r"\b(most (race )?points|points leader|highest points total)\b", text):
        return "season_points_leader"

    if re.search(r"\b(finished on the podium|top three)\b", text):
        return "race_podium"

    if re.search(r"\bhow many podium(?:s| finishes)\b", text):
        return "driver_season_podiums"

    asks_for_location = re.search(
        r"\b(?:where is|where's|location of)\b", text
    )
    if asks_for_location and (
        re.search(r"\b(?:circuit|track)\b", text) or extract_circuit(text)
    ):
        return "circuit_location"
    if re.search(r"\bhow many races did\b.*\bwin\b", text):
        return "constructor_season_wins"
    return "clarify"