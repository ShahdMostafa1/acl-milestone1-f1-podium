from pathlib import Path

import requests
from dotenv import dotenv_values


ENV_FILE = Path(__file__).resolve().parents[1] / ".env"

SEASON_POINTS_LEADER = """
MATCH (:Season {year: $year})<-[:IN_SEASON]-(:Race)
      <-[:FOR_RACE]-(res:Result)-[:BY_DRIVER]->(d:Driver)
WITH d, sum(res.points) AS Points,
     sum(CASE WHEN res.position = 1 THEN 1 ELSE 0 END) AS Wins
RETURN d.forename + ' ' + d.surname AS Driver, Points, Wins
ORDER BY Points DESC, Wins DESC, Driver ASC
LIMIT 1
"""


def _run_query(statement: str, parameters: dict) -> list[dict]:
    config = dotenv_values(ENV_FILE)
    required = ("NEO4J_QUERY_API_URL", "NEO4J_USERNAME", "NEO4J_PASSWORD")
    missing = [key for key in required if not config.get(key)]
    if missing:
        raise RuntimeError(f"Missing Aura settings in .env: {', '.join(missing)}")

    response = requests.post(
        config["NEO4J_QUERY_API_URL"],
        auth=(config["NEO4J_USERNAME"], config["NEO4J_PASSWORD"]),
        json={"statement": statement, "parameters": parameters},
        timeout=20,
    )
    response.raise_for_status()
    result = response.json()

    if result.get("errors"):
        raise RuntimeError(result["errors"][0]["message"])

    data = result["data"]
    return [dict(zip(data["fields"], row, strict=True)) for row in data["values"]]


def get_season_points_leader(year: int) -> list[dict]:
    return _run_query(SEASON_POINTS_LEADER, {"year": year})

DRIVER_SEASON_PODIUMS = """
MATCH (d:Driver {driverId: $driver_id})<-[:BY_DRIVER]-(res:Result)
      -[:FOR_RACE]->(race:Race)-[:IN_SEASON]->(:Season {year: $year})
WITH d, count(DISTINCT CASE
    WHEN res.position IN [1, 2, 3] THEN race
END) AS Podiums
RETURN d.forename + ' ' + d.surname AS Driver, $year AS Season, Podiums
LIMIT 1
"""


def get_driver_season_podiums(driver_id: int, year: int) -> list[dict]:
    return _run_query(
        DRIVER_SEASON_PODIUMS,
        {"driver_id": driver_id, "year": year},
    )

RACE_PODIUM = """
MATCH (:Race {raceId: $race_id})<-[:FOR_RACE]-(res:Result)
      -[:BY_DRIVER]->(d:Driver)
WHERE res.position IN [1, 2, 3]
RETURN res.position AS Position,
       d.forename + ' ' + d.surname AS Driver
ORDER BY Position ASC, Driver ASC
LIMIT 3
"""


def get_race_podium(race_id: int) -> list[dict]:
    return _run_query(RACE_PODIUM, {"race_id": race_id})

CIRCUIT_LOCATION = """
MATCH (c:Circuit {circuitId: $circuit_id})
RETURN c.circuit_name AS Circuit,
       c.circuit_loc AS Location,
       c.circuit_country AS Country
LIMIT 1
"""


def get_circuit_location(circuit_id: int) -> list[dict]:
    return _run_query(CIRCUIT_LOCATION, {"circuit_id": circuit_id})

CONSTRUCTOR_SEASON_WINS = """
MATCH (c:Constructor {constructorId: $constructor_id})
      <-[:FOR_CONSTRUCTOR]-(res:Result)
      -[:FOR_RACE]->(race:Race)-[:IN_SEASON]->(:Season {year: $year})
WITH c, count(DISTINCT CASE WHEN res.position = 1 THEN race END) AS Wins
RETURN c.constructor_name AS Constructor, $year AS Season, Wins
LIMIT 1
"""


def get_constructor_season_wins(constructor_id: int, year: int) -> list[dict]:
    return _run_query(
        CONSTRUCTOR_SEASON_WINS,
        {"constructor_id": constructor_id, "year": year},
    )

DRIVER_POLES = """
MATCH (d:Driver {driverId: $driver_id})<-[:BY_DRIVER]-(q:Qualifying)
      -[:FOR_RACE]->(race:Race)-[:IN_SEASON]->(:Season {year: $year})
WHERE q.position IS NOT NULL
WITH d, count(DISTINCT CASE WHEN q.position = 1 THEN race END) AS Poles
RETURN d.forename + ' ' + d.surname AS Driver, $year AS Season, Poles
LIMIT 1
"""


def get_driver_poles(driver_id: int, year: int) -> list[dict]:
    return _run_query(DRIVER_POLES, {"driver_id": driver_id, "year": year})

RACE_FASTEST_PIT_STOP = """
MATCH (:Race {raceId: $race_id})<-[:FOR_RACE]-(p:PitStop)
      -[:BY_DRIVER]->(d:Driver)
WHERE p.milliseconds > 0
RETURN d.forename + ' ' + d.surname AS Driver,
       p.lap AS Lap,
       p.milliseconds AS Milliseconds,
       p.milliseconds / 1000.0 AS Seconds
ORDER BY Milliseconds ASC, Driver ASC, Lap ASC
LIMIT 1
"""


def get_race_fastest_pit_stop(race_id: int) -> list[dict]:
    return _run_query(RACE_FASTEST_PIT_STOP, {"race_id": race_id})

SEASON_DRIVER_COUNT = """
MATCH (s:Season {year: $year})<-[:IN_SEASON]-(:Race)
      <-[:FOR_RACE]-(:Result)-[:BY_DRIVER]->(d:Driver)
RETURN s.year AS Season, count(DISTINCT d) AS DriverCount
LIMIT 1
"""


def get_season_driver_count(year: int) -> list[dict]:
    return _run_query(SEASON_DRIVER_COUNT, {"year": year})

DRIVER_CIRCUIT_WINS = """
MATCH (d:Driver {driverId: $driver_id})<-[:BY_DRIVER]-(res:Result)
      -[:FOR_RACE]->(race:Race)-[:AT_CIRCUIT]->(c:Circuit {circuitId: $circuit_id})
MATCH (race)-[:IN_SEASON]->(s:Season)
WHERE s.year >= $year_start AND s.year <= $year_end
WITH d, c, count(DISTINCT CASE WHEN res.position = 1 THEN race END) AS Wins
RETURN d.forename + ' ' + d.surname AS Driver,
       c.circuit_name AS Circuit,
       $year_start AS StartYear,
       $year_end AS EndYear,
       Wins
LIMIT 1
"""


def get_driver_circuit_wins(
    driver_id: int, circuit_id: int, year_start: int, year_end: int
) -> list[dict]:
    return _run_query(
        DRIVER_CIRCUIT_WINS,
        {
            "driver_id": driver_id,
            "circuit_id": circuit_id,
            "year_start": year_start,
            "year_end": year_end,
        },
    )

TEAMMATE_HEAD_TO_HEAD = """
MATCH (d1:Driver {driverId: $driver_1_id})<-[:BY_DRIVER]-(r1:Result)
      -[:FOR_RACE]->(race:Race)<-[:FOR_RACE]-(r2:Result)
      -[:BY_DRIVER]->(d2:Driver {driverId: $driver_2_id})
MATCH (r1)-[:FOR_CONSTRUCTOR]->(c:Constructor {constructorId: $constructor_id})
      <-[:FOR_CONSTRUCTOR]-(r2)
MATCH (race)-[:IN_SEASON]->(s:Season)
WHERE d1 <> d2
  AND r1.positionOrder IS NOT NULL
  AND r2.positionOrder IS NOT NULL
  AND ($year IS NULL OR s.year = $year)
WITH d1, d2, c, race,
     min(r1.positionOrder) AS FirstPosition,
     min(r2.positionOrder) AS SecondPosition
RETURN d1.forename + ' ' + d1.surname AS Driver1,
       d2.forename + ' ' + d2.surname AS Driver2,
       c.constructor_name AS Constructor,
       count(*) AS SharedRaces,
       count(CASE WHEN FirstPosition < SecondPosition THEN 1 END) AS Driver1Ahead,
       count(CASE WHEN SecondPosition < FirstPosition THEN 1 END) AS Driver2Ahead,
       count(CASE WHEN FirstPosition = SecondPosition THEN 1 END) AS Ties
LIMIT 1
"""


def get_teammate_head_to_head(
    driver_1_id: int,
    driver_2_id: int,
    constructor_id: int,
    year: int | None = None,
) -> list[dict]:
    return _run_query(
        TEAMMATE_HEAD_TO_HEAD,
        {
            "driver_1_id": driver_1_id,
            "driver_2_id": driver_2_id,
            "constructor_id": constructor_id,
            "year": year,
        },
    )

QUERY_TEMPLATES = {
    "season_points_leader": (SEASON_POINTS_LEADER, ("year",)),
    "driver_season_podiums": (DRIVER_SEASON_PODIUMS, ("driver_id", "year")),
    "race_podium": (RACE_PODIUM, ("race_id",)),
    "circuit_location": (CIRCUIT_LOCATION, ("circuit_id",)),
    "constructor_season_wins": (
        CONSTRUCTOR_SEASON_WINS, ("constructor_id", "year")
    ),
    "driver_poles": (DRIVER_POLES, ("driver_id", "year")),
    "race_fastest_pit_stop": (RACE_FASTEST_PIT_STOP, ("race_id",)),
    "season_driver_count": (SEASON_DRIVER_COUNT, ("year",)),
    "driver_circuit_wins": (
        DRIVER_CIRCUIT_WINS,
        ("driver_id", "circuit_id", "year_start", "year_end"),
    ),
    "teammate_head_to_head": (
        TEAMMATE_HEAD_TO_HEAD,
        ("driver_1_id", "driver_2_id", "constructor_id"),
    ),
}


def retrieve_graph(intent: str, entities: dict) -> dict:
    if intent not in QUERY_TEMPLATES:
        raise ValueError(f"No graph query configured for {intent}")

    cypher, required = QUERY_TEMPLATES[intent]
    missing = [key for key in required if entities.get(key) is None]
    if missing:
        raise ValueError(f"Missing query parameters: {', '.join(missing)}")

    parameters = {key: entities[key] for key in required}
    if intent == "teammate_head_to_head":
        parameters["year"] = entities.get("year")

    rows = _run_query(cypher, parameters)
    result = {
        "intent": intent,
        "status": "ready" if rows else "empty",
        "cypher": cypher,
        "parameters": parameters,
        "rows": rows,
    }
    if not rows:
        result["message"] = "The knowledge graph has no data for that question."

    return result