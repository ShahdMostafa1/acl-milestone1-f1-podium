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

    if re.search(r"\b(?:how many|number of|count of) (?:pole positions?|poles)\b", text):
        return "driver_poles"

    if re.search(r"\b(?:fastest|quickest) pit[- ]stops?\b", text):
        return "race_fastest_pit_stop"

    if re.search(r"\b(?:how many|number of) (?:different |unique )?drivers\b", text):
        if "grand prix" not in text:
            return "season_driver_count"

    if re.search(r"\bhow many times did\b.*\bwin\b.*\bat\b", text):
        return "driver_circuit_wins"

    if re.search(r"\bfinished ahead (?:more often|more times)\b", text):
        return "teammate_head_to_head"

    if re.search(
        r"\b(?:weather|forecast|recipe|premier league|champions league)\b"
        r"|\bcapital city\b"
        r"|\b(?:what is|what's) the capital of\b",
        text,
    ):
        return "out_of_scope"
    return "clarify"
