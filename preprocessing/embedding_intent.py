from functools import lru_cache

from sentence_transformers import SentenceTransformer

from .intent import classify_intent


EXAMPLES = {
    "season_points_leader": [
        "Who led the drivers in race points in 2022?",
        "Which driver had the highest points total in 2019?",
    ],
    "driver_season_podiums": [
        "Count Charles Leclerc's podium finishes in 2024.",
        "How many top-three finishes did Fernando Alonso earn in 2023?",
    ],
    "constructor_season_wins": [
        "How many races did Ferrari win in 2018?",
        "What was Red Bull's race win total for the 2022 season?",
    ],
    "teammate_head_to_head": [
        "Who finished ahead more often, Norris or Ricciardo at McLaren?",
        "Compare Vettel and Charles Leclerc's race finishes as Ferrari teammates.",
    ],
    "race_podium": [
        "Name the top three finishers at the 2022 Monaco Grand Prix.",
        "Which drivers made the podium at the 2021 Turkish Grand Prix?",
    ],
    "circuit_location": [
        "What city is the Monza circuit in?",
        "Tell me where the Suzuka track is located.",
    ],
    "driver_poles": [
        "How many pole positions did Charles Leclerc earn in 2019?",
        "Count Sebastian Vettel's poles in the 2013 season.",
    ],
    "race_fastest_pit_stop": [
        "Which driver had the quickest pit stop at the 2022 Dutch Grand Prix?",
        "Find the shortest pit stop at the 2023 British Grand Prix.",
    ],
    "season_driver_count": [
        "How many unique drivers took part in the 2018 season?",
        "Count the drivers who entered races in 2022.",
    ],
    "driver_circuit_wins": [
        "How often did Lewis Hamilton win at Silverstone from 2015 to 2021?",
        "Count Max Verstappen's wins at Zandvoort between 2021 and 2024.",
    ],
    "podium_prediction": [
        "Predict Oscar Piastri's podium chances at the 2024 Belgian Grand Prix.",
        "Will Fernando Alonso finish on the podium at the next race?",
        "Predict Charles Leclerc at the 2023 Italian Grand Prix.",
        "Predict Max Verstappen at the 2024 Japanese Grand Prix.",
        "Estimate the podium probability for George Russell at the British Grand Prix.",
    ],
    "out_of_scope": [
        "What is the weather forecast for Madrid?",
        "Give me a recipe for chocolate cake.",
    ],
}


@lru_cache(maxsize=1)
def _load_examples():
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu",
    )
    labels = []
    phrases = []

    for label, examples in EXAMPLES.items():
        labels.extend([label] * len(examples))
        phrases.extend(examples)

    vectors = model.encode(phrases, normalize_embeddings=True)
    return model, labels, vectors


def classify_embedding_intent(
    question: str,
    min_score: float = 0.45,
    min_margin: float = 0.05,
) -> str:
    question = question.strip()
    if not question:
        return "clarify"

    # An explicit rule can recognize an unsupported topic.
    if classify_intent(question) == "out_of_scope":
        return "out_of_scope"

    model, labels, vectors = _load_examples()
    question_vector = model.encode(question, normalize_embeddings=True)
    similarities = vectors @ question_vector

    best_by_intent = {}
    for label, similarity in zip(labels, similarities, strict=True):
        score = float(similarity)
        best_by_intent[label] = max(score, best_by_intent.get(label, -1.0))

    ranked = sorted(best_by_intent.items(), key=lambda item: item[1], reverse=True)
    best_label, best_score = ranked[0]
    runner_up_score = ranked[1][1]

    if best_label == "out_of_scope":
        return "clarify"

    if best_score < min_score or best_score - runner_up_score < min_margin:
        return "clarify"

    return best_label