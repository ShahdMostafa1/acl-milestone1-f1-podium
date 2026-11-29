import csv
import re
from pathlib import Path


DRIVERS_CSV = Path(__file__).resolve().parents[1] / "data" / "drivers.csv"
RACES_CSV = DRIVERS_CSV.with_name("races.csv")


def extract_year(question: str) -> dict[str, int]:
    """Return a single season year when the question names one."""
    years = set(re.findall(r"\b(?:19|20)\d{2}\b", question))

    if len(years) == 1:
        return {"year": int(years.pop())}

    return {}


def extract_driver(question: str) -> dict:
    """Resolve one driver by full name or an unambiguous surname."""
    text = " ".join(question.casefold().split())

    with DRIVERS_CSV.open(encoding="utf-8-sig", newline="") as file:
        drivers = list(csv.DictReader(file))

    full_name_matches = []
    surname_matches = []

    for driver in drivers:
        full_name = f"{driver['forename']} {driver['surname']}".casefold()
        surname = driver["surname"].casefold()

        if re.search(rf"(?<!\w){re.escape(full_name)}(?!\w)", text):
            full_name_matches.append(driver)
        if re.search(rf"(?<!\w){re.escape(surname)}(?!\w)", text):
            surname_matches.append(driver)

    matches = full_name_matches or surname_matches

    if len(matches) == 1:
        driver = matches[0]
        return {
            "driver_id": int(driver["driverId"]),
            "driver_name": f"{driver['forename']} {driver['surname']}",
        }

    if matches:
        return {
            "driver_candidates": sorted(
                f"{driver['forename']} {driver['surname']}" for driver in matches
            )
        }

    return {}


def extract_race(question: str, year: int | None = None) -> dict:
    """Find a Grand Prix name and resolve its race ID when the year is known."""
    text = " ".join(question.casefold().split())
    matches = []

    with RACES_CSV.open(encoding="utf-8-sig", newline="") as file:
        for race in csv.DictReader(file):
            if year is not None and int(race["year"]) != year:
                continue

            name = race["name"].casefold()
            if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text):
                matches.append(race)

    if year is None:
        names = {race["name"] for race in matches}
        return {"race_name": names.pop()} if len(names) == 1 else {}

    if len(matches) != 1:
        return {}

    race = matches[0]
    return {"race_id": int(race["raceId"]), "race_name": race["name"]}

CIRCUITS_CSV = DRIVERS_CSV.with_name("circuits.csv")


def extract_circuit(question: str) -> dict:
    """Resolve a circuit by name, short reference, or city."""
    text = " ".join(question.casefold().split())
    matches = []

    with CIRCUITS_CSV.open(encoding="utf-8-sig", newline="") as file:
        for circuit in csv.DictReader(file):
            aliases = (
                circuit["name"],
                circuit["circuitRef"].replace("_", " "),
                circuit["location"],
            )
            for alias in aliases:
                alias = " ".join(alias.casefold().split())
                if alias and re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text):
                    matches.append((len(alias), circuit))

    if not matches:
        return {}

    longest = max(length for length, _ in matches)
    candidates = {
        circuit["circuitId"]: circuit
        for length, circuit in matches
        if length == longest
    }

    if len(candidates) > 1:
        return {
            "circuit_candidates": sorted(c["name"] for c in candidates.values())
        }

    circuit = next(iter(candidates.values()))
    return {
        "circuit_id": int(circuit["circuitId"]),
        "circuit_name": circuit["name"],
    }
CONSTRUCTORS_CSV = DRIVERS_CSV.with_name("constructors.csv")


def extract_constructor(question: str) -> dict:
    """Resolve a constructor by name, short reference, or common alias."""
    text = " ".join(question.casefold().split())
    matches = []

    with CONSTRUCTORS_CSV.open(encoding="utf-8-sig", newline="") as file:
        for constructor in csv.DictReader(file):
            ref = constructor["constructorRef"]
            aliases = [constructor["name"], ref.replace("_", " ")]
            if ref == "mercedes":
                aliases.append("mercedes amg")

            for alias in aliases:
                words = alias.casefold().split()
                if not words:
                    continue

                pattern = r"\s*".join(re.escape(word) for word in words)
                if re.search(rf"(?<!\w){pattern}(?!\w)", text):
                    matches.append((sum(map(len, words)), constructor))

    if not matches:
        return {}

    longest = max(length for length, _ in matches)
    candidates = {
        team["constructorId"]: team
        for length, team in matches
        if length == longest
    }

    if len(candidates) > 1:
        return {
            "constructor_candidates": sorted(team["name"] for team in candidates.values())
        }

    team = next(iter(candidates.values()))
    return {
        "constructor_id": int(team["constructorId"]),
        "constructor_name": team["name"],
    }

def extract_year_range(question: str) -> dict[str, int]:
    """Return the start and end of an explicitly stated season range."""
    year = r"((?:19|20)\d{2})"
    patterns = (
        rf"\bbetween\s+{year}\s+and\s+{year}\b",
        rf"\bfrom\s+{year}\s+to\s+{year}\b",
        rf"\b{year}\s*[-–—]\s*{year}\b",
    )

    for pattern in patterns:
        match = re.search(pattern, question, flags=re.IGNORECASE)
        if match:
            start, end = map(int, match.groups())
            if start <= end:
                return {"year_start": start, "year_end": end}
            return {}

    return {}
def extract_driver_pair(question: str) -> dict:
    """Resolve two drivers in a comparison question."""
    parts = re.split(
        r"\s+(?:or|and|versus|vs\.?)\s+",
        question.strip(),
        maxsplit=1,
        flags=re.IGNORECASE,
    )
    if len(parts) != 2:
        return {}

    first_text, second_text = parts
    second_text = re.split(
        r"\s+(?:at|for|with)\s+", second_text, maxsplit=1, flags=re.IGNORECASE
    )[0]

    first = extract_driver(first_text)
    second = extract_driver(second_text)

    for driver in (first, second):
        if "driver_candidates" in driver:
            return {"driver_candidates": driver["driver_candidates"]}

    if not first or not second or first["driver_id"] == second["driver_id"]:
        return {}

    return {
        "driver_1_id": first["driver_id"],
        "driver_1_name": first["driver_name"],
        "driver_2_id": second["driver_id"],
        "driver_2_name": second["driver_name"],
    }