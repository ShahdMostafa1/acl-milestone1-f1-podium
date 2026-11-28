from .entities import (
    extract_circuit,
    extract_constructor,
    extract_driver,
    extract_race,
    extract_year,
)
from .intent import classify_intent

def preprocess_question(question: str) -> dict:
    intent = classify_intent(question)
    result = {"intent": intent, "entities": {}}

    if intent == "clarify":
        return {**result, "status": "clarify", "message": "Could you rephrase?"}

    if intent not in {
        "season_points_leader",
        "driver_season_podiums",
        "race_podium",
        "podium_prediction",
        "circuit_location",
        "constructor_season_wins",
    }:
        return {**result, "status": "pending"}

    entities = result["entities"]
    entities.update(extract_year(question))

    if intent in {"driver_season_podiums", "podium_prediction"}:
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
    if intent == "circuit_location":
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
        return {**result, "status": "ready"}
    if "year" not in entities:
        return {
            **result,
            "status": "clarify",
            "message": "Which season year do you mean?",
        }

    if intent == "race_podium":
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