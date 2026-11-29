from .entities import (
    extract_circuit,
    extract_constructor,
    extract_driver,
    extract_race,
    extract_year,
    extract_year_range,
    extract_driver_pair,
)
from .intent import classify_intent

def preprocess_question(question: str, *, intent: str | None = None) -> dict:
    if intent is None:
        intent = classify_intent(question)
    result = {"intent": intent, "entities": {}}
    if intent == "out_of_scope":
        return {
            **result,
            "status": "out_of_scope",
            "message": "My Formula 1 data doesn't cover that question.",
        }

    if intent == "clarify":
        return {**result, "status": "clarify", "message": "Could you rephrase?"}

    if intent not in {
        "season_points_leader",
        "driver_season_podiums",
        "race_podium",
        "podium_prediction",
        "circuit_location",
        "constructor_season_wins",
        "driver_poles",
        "race_fastest_pit_stop",
        "season_driver_count",
        "driver_circuit_wins",
        "teammate_head_to_head",
    }:
        return {**result, "status": "pending"}

    entities = result["entities"]
    entities.update(extract_year(question))

    if intent in {"driver_season_podiums","driver_poles", "driver_circuit_wins","podium_prediction"}:
        driver = extract_driver(question)

        if "driver_candidates" in driver:
            names = ", ".join(driver["driver_candidates"])
            return {
                **result,
                "status": "clarify",
                "message": f"Which driver do you mean: {names}?",
            }

        if not driver:
            return {
                **result,
                "status": "clarify",
                "message": "Which driver do you mean?",
            }

        entities.update(driver)

    if intent == "podium_prediction":
        race = extract_race(question, entities.get("year"))

        if "grand prix" in question.casefold() and not race:
            return {
                **result,
                "status": "clarify",
                "message": "I couldn't match that Grand Prix. Can you check its name or year?",
            }

        entities.update(race)
        return {**result, "status": "ready"}
    if intent in {"circuit_location", "driver_circuit_wins"}:
        circuit = extract_circuit(question)

        if "circuit_candidates" in circuit:
            names = ", ".join(circuit["circuit_candidates"])
            return {
                **result,
                "status": "clarify",
                "message": f"Which circuit do you mean: {names}?",
            }

        if not circuit:
            return {
                **result,
                "status": "clarify",
                "message": "Which circuit do you mean?",
            }

        entities.update(circuit)
        if intent == "driver_circuit_wins":
            season_range = extract_year_range(question)
            if not season_range:
                return {
                    **result,
                    "status": "clarify",
                    "message": "Which seasons should I check? For example, between 2014 and 2020.",
                }

            entities.update(season_range)
        return {**result, "status": "ready"}

    if intent == "teammate_head_to_head":
        pair = extract_driver_pair(question)

        if "driver_candidates" in pair:
            names = ", ".join(pair["driver_candidates"])
            return {
                **result,
                "status": "clarify",
                "message": f"Which driver do you mean: {names}?",
            }

        if not pair:
            return {
                **result,
                "status": "clarify",
                "message": "Which two different drivers should I compare?",
            }

        entities.update(pair)
        constructor = extract_constructor(question)

        if "constructor_candidates" in constructor:
            names = ", ".join(constructor["constructor_candidates"])
            return {
                **result,
                "status": "clarify",
                "message": f"Which constructor do you mean: {names}?",
            }

        if not constructor:
            return {
                **result,
                "status": "clarify",
                "message": "Which constructor should I compare them at?",
            }

        entities.update(constructor)
        return {**result, "status": "ready"}
    if "year" not in entities:
        return {
            **result,
            "status": "clarify",
            "message": "Which season year do you mean?",
        }

    if intent in {"race_podium", "race_fastest_pit_stop"}:
        race = extract_race(question, entities["year"])
        if not race:
            return {
                **result,
                "status": "clarify",
                "message": "Which Grand Prix do you mean? Please give its full name.",
            }
        entities.update(race)

    if intent == "constructor_season_wins":
        constructor = extract_constructor(question)

        if "constructor_candidates" in constructor:
            names = ", ".join(constructor["constructor_candidates"])
            return {
                **result,
                "status": "clarify",
                "message": f"Which constructor do you mean: {names}?",
            }

        if not constructor:
            return {
                **result,
                "status": "clarify",
                "message": "Which constructor do you mean?",
            }

        entities.update(constructor)
    return {**result, "status": "ready"}