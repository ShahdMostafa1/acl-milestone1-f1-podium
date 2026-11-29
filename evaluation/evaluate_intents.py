import csv
from pathlib import Path

from sklearn.metrics import accuracy_score, confusion_matrix

from preprocessing.embedding_intent import classify_embedding_intent
from preprocessing.intent import classify_intent


def main():
    folder = Path(__file__).resolve().parent

    with (folder / "intent_test.csv").open(
        encoding="utf-8-sig", newline=""
    ) as file:
        rows = list(csv.DictReader(file))

    expected = [row["expected_intent"] for row in rows]
    questions = [row["question"] for row in rows]

    predictions = {
        "rule_based": [classify_intent(question) for question in questions],
        "embedding": [classify_embedding_intent(question) for question in questions],
    }

    # Include clarify so the matrix shows when a classifier asked for a rephrase.
    labels = sorted(set(expected) | {label for values in predictions.values() for label in values})

    for name, predicted in predictions.items():
        accuracy = accuracy_score(expected, predicted)
        correct = sum(actual == guess for actual, guess in zip(expected, predicted))
        print(f"{name}: {accuracy:.2%} ({correct}/{len(expected)} correct)")
        print(f"  Clarifications: {predicted.count('clarify')}")

        matrix = confusion_matrix(expected, predicted, labels=labels)
        with (folder / f"{name}_confusion_matrix.csv").open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["expected / predicted", *labels])
            for label, counts in zip(labels, matrix):
                writer.writerow([label, *counts])

    with (folder / "intent_predictions.csv").open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["question", "expected_intent", *predictions])
        writer.writerows(
            zip(questions, expected, predictions["rule_based"], predictions["embedding"])
        )


if __name__ == "__main__":
    main()