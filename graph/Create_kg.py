
import csv
from pathlib import Path
from datetime import date
from neo4j import GraphDatabase


# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).parent
BATCH_SIZE = 1000


def read_config():
    config = {}

    with open(BASE_DIR / "config.txt", "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" in line:
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()

    required_keys = ["URI", "USERNAME", "PASSWORD"]

    for key in required_keys:
        if key not in config or not config[key]:
            raise ValueError(f"Missing configuration value: {key}")

    return config


config = read_config()

driver_connection = GraphDatabase.driver(
    config["URI"],
    auth=(config["USERNAME"], config["PASSWORD"])
)

DATABASE = config.get("DATABASE")


# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def read_csv(filename):
    path = BASE_DIR / filename

    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def clean_value(value):
    if value is None:
        return None

    value = value.strip()

    if value == "" or value == r"\N":
        return None

    return value


def convert_integer(value):
    value = clean_value(value)
    return int(value) if value is not None else None


def convert_float(value):
    value = clean_value(value)
    return float(value) if value is not None else None


def convert_date(value):
    value = clean_value(value)
    return date.fromisoformat(value) if value is not None else None


def remove_missing(properties):
    return {
        key: value
        for key, value in properties.items()
        if value is not None
    }


def run_batches(session, query, rows):
    for start in range(0, len(rows), BATCH_SIZE):
        batch = rows[start:start + BATCH_SIZE]
        session.run(query, rows=batch).consume()


# ============================================================
# 3. UNIQUENESS CONSTRAINTS
# ============================================================

def create_constraints(session):

    constraints = [
        """
        CREATE CONSTRAINT driver_id IF NOT EXISTS
        FOR (n:Driver) REQUIRE n.driverId IS UNIQUE
        """,
        """
        CREATE CONSTRAINT constructor_id IF NOT EXISTS
        FOR (n:Constructor) REQUIRE n.constructorId IS UNIQUE
        """,
        """
        CREATE CONSTRAINT circuit_id IF NOT EXISTS
        FOR (n:Circuit) REQUIRE n.circuitId IS UNIQUE
        """,
        """
        CREATE CONSTRAINT season_year IF NOT EXISTS
        FOR (n:Season) REQUIRE n.year IS UNIQUE
        """,
        """
        CREATE CONSTRAINT status_id IF NOT EXISTS
        FOR (n:Status) REQUIRE n.statusId IS UNIQUE
        """,
        """
        CREATE CONSTRAINT race_id IF NOT EXISTS
        FOR (n:Race) REQUIRE n.raceId IS UNIQUE
        """,
        """
        CREATE CONSTRAINT result_id IF NOT EXISTS
        FOR (n:Result) REQUIRE n.resultId IS UNIQUE
        """,
        """
        CREATE CONSTRAINT qualifying_id IF NOT EXISTS
        FOR (n:Qualifying) REQUIRE n.qualifyId IS UNIQUE
        """,
        """
        CREATE CONSTRAINT pitstop_event_id IF NOT EXISTS
        FOR (n:PitStop) REQUIRE n.eventId IS UNIQUE
        """
    ]

    for query in constraints:
        session.run(query).consume()

    print("All uniqueness constraints are ready.")


# ============================================================
# 4. ENTITY NODES
# ============================================================

# -------------------- DRIVER --------------------

def import_drivers(session):

    rows = read_csv("drivers.csv")
    prepared_rows = []

    for row in rows:

        driver = {
            "driverId": convert_integer(row["driverId"]),
            "driverRef": clean_value(row["driverRef"]),
            "number": convert_integer(row["number"]),
            "code": clean_value(row["code"]),
            "forename": clean_value(row["forename"]),
            "surname": clean_value(row["surname"]),
            "dob": convert_date(row["dob"]),
            "nationality": clean_value(row["nationality"])
        }

        prepared_rows.append(remove_missing(driver))

    query = """
    UNWIND $rows AS row
    MERGE (d:Driver {driverId: row.driverId})
    SET d += row
    """

    run_batches(session, query, prepared_rows)

    print(f"Drivers imported: {len(prepared_rows)}")


# -------------------- CONSTRUCTOR --------------------

def import_constructors(session):

    rows = read_csv("constructors.csv")
    prepared_rows = []

    for row in rows:

        constructor = {
            "constructorId": convert_integer(row["constructorId"]),
            "constructorRef": clean_value(row["constructorRef"]),
            "constructor_name": clean_value(row["name"]),
            "constructor_nationality": clean_value(row["nationality"])
        }

        prepared_rows.append(remove_missing(constructor))

    query = """
    UNWIND $rows AS row
    MERGE (c:Constructor {constructorId: row.constructorId})
    SET c += row
    """

    run_batches(session, query, prepared_rows)

    print(f"Constructors imported: {len(prepared_rows)}")


# -------------------- CIRCUIT --------------------

def import_circuits(session):

    rows = read_csv("circuits.csv")
    prepared_rows = []

    for row in rows:

        circuit = {
            "circuitId": convert_integer(row["circuitId"]),
            "circuitRef": clean_value(row["circuitRef"]),
            "circuit_name": clean_value(row["name"]),
            "circuit_loc": clean_value(row["location"]),
            "circuit_country": clean_value(row["country"]),
            "lat": convert_float(row["lat"]),
            "lng": convert_float(row["lng"]),
            "alt": convert_integer(row["alt"])
        }

        prepared_rows.append(remove_missing(circuit))

    query = """
    UNWIND $rows AS row
    MERGE (c:Circuit {circuitId: row.circuitId})
    SET c += row
    """

    run_batches(session, query, prepared_rows)

    print(f"Circuits imported: {len(prepared_rows)}")


# -------------------- SEASON --------------------

def import_seasons(session):

    rows = read_csv("seasons.csv")
    prepared_rows = []

    for row in rows:

        season = {
            "year": convert_integer(row["year"])
        }

        prepared_rows.append(remove_missing(season))

    query = """
    UNWIND $rows AS row
    MERGE (s:Season {year: row.year})
    SET s += row
    """

    run_batches(session, query, prepared_rows)

    print(f"Seasons imported: {len(prepared_rows)}")


# -------------------- STATUS --------------------

def import_status(session):

    rows = read_csv("status.csv")
    prepared_rows = []

    for row in rows:

        status = {
            "statusId": convert_integer(row["statusId"]),
            "status": clean_value(row["status"])
        }

        prepared_rows.append(remove_missing(status))

    query = """
    UNWIND $rows AS row
    MERGE (s:Status {statusId: row.statusId})
    SET s += row
    """

    run_batches(session, query, prepared_rows)

    print(f"Statuses imported: {len(prepared_rows)}")


# -------------------- RACE --------------------

def import_races(session):

    rows = read_csv("races.csv")
    prepared_rows = []

    for row in rows:

        race = {
            "raceId": convert_integer(row["raceId"]),
            "year": convert_integer(row["year"]),
            "round": convert_integer(row["round"]),
            "name": clean_value(row["name"]),
            "date": convert_date(row["date"]),
            "time": clean_value(row["time"])
        }

        prepared_rows.append(remove_missing(race))

    query = """
    UNWIND $rows AS row
    MERGE (r:Race {raceId: row.raceId})
    SET r += row
    """

    run_batches(session, query, prepared_rows)

    print(f"Races imported: {len(prepared_rows)}")


# ============================================================
# 5. FACT NODES
# ============================================================

# -------------------- RESULT --------------------

def import_results(session):

    rows = read_csv("results.csv")
    prepared_rows = []

    for row in rows:

        result = {
            "resultId": convert_integer(row["resultId"]),
            "number": convert_integer(row["number"]),
            "grid": convert_integer(row["grid"]),
            "position": convert_integer(row["position"]),
            "positionText": clean_value(row["positionText"]),
            "positionOrder": convert_integer(row["positionOrder"]),
            "points": convert_float(row["points"]),
            "laps": convert_integer(row["laps"]),
            "time": clean_value(row["time"]),
            "milliseconds": convert_integer(row["milliseconds"]),
            "fastestLap": convert_integer(row["fastestLap"]),
            "rank": convert_integer(row["rank"]),
            "fastestLapTime": clean_value(row["fastestLapTime"]),
            "fastestLapSpeed": convert_float(row["fastestLapSpeed"])
        }

        prepared = remove_missing(result)

        prepared.update({
            "raceId": convert_integer(row["raceId"]),
            "driverId": convert_integer(row["driverId"]),
            "constructorId": convert_integer(row["constructorId"]),
            "statusId": convert_integer(row["statusId"])
        })

        prepared_rows.append(prepared)

    query = """
    UNWIND $rows AS row
    MERGE (res:Result {resultId: row.resultId})
    SET res += row
    REMOVE res.raceId, res.driverId,
           res.constructorId, res.statusId
    """

    run_batches(session, query, prepared_rows)

    print(f"Results imported: {len(prepared_rows)}")


# -------------------- QUALIFYING --------------------

def import_qualifying(session):

    rows = read_csv("qualifying.csv")
    prepared_rows = []

    for row in rows:

        qualifying = {
            "qualifyId": convert_integer(row["qualifyId"]),
            "number": convert_integer(row["number"]),
            "position": convert_integer(row["position"]),
            "q1": clean_value(row["q1"]),
            "q2": clean_value(row["q2"]),
            "q3": clean_value(row["q3"])
        }

        prepared = remove_missing(qualifying)

        prepared.update({
            "raceId": convert_integer(row["raceId"]),
            "driverId": convert_integer(row["driverId"]),
            "constructorId": convert_integer(row["constructorId"])
        })

        prepared_rows.append(prepared)

    query = """
    UNWIND $rows AS row
    MERGE (q:Qualifying {qualifyId: row.qualifyId})
    SET q += row
    REMOVE q.raceId, q.driverId, q.constructorId
    """

    run_batches(session, query, prepared_rows)

    print(f"Qualifying imported: {len(prepared_rows)}")


# -------------------- PIT STOP --------------------

def import_pit_stops(session):

    rows = read_csv("pit_stops.csv")
    prepared_rows = []

    for row in rows:

        race_id = convert_integer(row["raceId"])
        driver_id = convert_integer(row["driverId"])
        stop = convert_integer(row["stop"])

        event_id = f"{race_id}:{driver_id}:{stop}"

        pit_stop = {
            "eventId": event_id,
            "stop": stop,
            "lap": convert_integer(row["lap"]),
            "time": clean_value(row["time"]),
            "duration": clean_value(row["duration"]),
            "milliseconds": convert_integer(row["milliseconds"]),
            "raceId": race_id,
            "driverId": driver_id
        }

        prepared_rows.append(remove_missing(pit_stop))

    query = """
    UNWIND $rows AS row
    MERGE (p:PitStop {eventId: row.eventId})
    SET p.stop = row.stop,
        p.lap = row.lap,
        p.time = row.time,
        p.duration = row.duration,
        p.milliseconds = row.milliseconds
    """

    run_batches(session, query, prepared_rows)

    print(f"Pit stops imported: {len(prepared_rows)}")


# ============================================================
# 6. RELATIONSHIPS
# ============================================================

def import_relationships(session):

    # RACE -> CIRCUIT

    rows = read_csv("races.csv")

    data = [
        {
            "raceId": convert_integer(row["raceId"]),
            "circuitId": convert_integer(row["circuitId"])
        }
        for row in rows
    ]

    query = """
    UNWIND $rows AS row
    MATCH (r:Race {raceId: row.raceId})
    MATCH (c:Circuit {circuitId: row.circuitId})
    MERGE (r)-[:AT_CIRCUIT]->(c)
    """

    run_batches(session, query, data)

    print("AT_CIRCUIT relationships imported.")


    # RACE -> SEASON

    data = [
        {
            "raceId": convert_integer(row["raceId"]),
            "year": convert_integer(row["year"])
        }
        for row in rows
    ]

    query = """
    UNWIND $rows AS row
    MATCH (r:Race {raceId: row.raceId})
    MATCH (s:Season {year: row.year})
    MERGE (r)-[:IN_SEASON]->(s)
    """

    run_batches(session, query, data)

    print("IN_SEASON relationships imported.")


    # RESULT RELATIONSHIPS

    rows = read_csv("results.csv")

    data = [
        {
            "resultId": convert_integer(row["resultId"]),
            "raceId": convert_integer(row["raceId"]),
            "driverId": convert_integer(row["driverId"]),
            "constructorId": convert_integer(row["constructorId"]),
            "statusId": convert_integer(row["statusId"])
        }
        for row in rows
    ]

    query = """
    UNWIND $rows AS row
    MATCH (res:Result {resultId: row.resultId})
    MATCH (r:Race {raceId: row.raceId})
    MERGE (res)-[:FOR_RACE]->(r)
    """

    run_batches(session, query, data)

    query = """
    UNWIND $rows AS row
    MATCH (res:Result {resultId: row.resultId})
    MATCH (d:Driver {driverId: row.driverId})
    MERGE (res)-[:BY_DRIVER]->(d)
    """

    run_batches(session, query, data)

    query = """
    UNWIND $rows AS row
    MATCH (res:Result {resultId: row.resultId})
    MATCH (c:Constructor {constructorId: row.constructorId})
    MERGE (res)-[:FOR_CONSTRUCTOR]->(c)
    """

    run_batches(session, query, data)

    query = """
    UNWIND $rows AS row
    MATCH (res:Result {resultId: row.resultId})
    MATCH (s:Status {statusId: row.statusId})
    MERGE (res)-[:HAS_STATUS]->(s)
    """

    run_batches(session, query, data)

    print("Result relationships imported.")


    # QUALIFYING RELATIONSHIPS

    rows = read_csv("qualifying.csv")

    data = [
        {
            "qualifyId": convert_integer(row["qualifyId"]),
            "raceId": convert_integer(row["raceId"]),
            "driverId": convert_integer(row["driverId"]),
            "constructorId": convert_integer(row["constructorId"])
        }
        for row in rows
    ]

    query = """
    UNWIND $rows AS row
    MATCH (q:Qualifying {qualifyId: row.qualifyId})
    MATCH (r:Race {raceId: row.raceId})
    MERGE (q)-[:FOR_RACE]->(r)
    """

    run_batches(session, query, data)

    query = """
    UNWIND $rows AS row
    MATCH (q:Qualifying {qualifyId: row.qualifyId})
    MATCH (d:Driver {driverId: row.driverId})
    MERGE (q)-[:BY_DRIVER]->(d)
    """

    run_batches(session, query, data)

    query = """
    UNWIND $rows AS row
    MATCH (q:Qualifying {qualifyId: row.qualifyId})
    MATCH (c:Constructor {constructorId: row.constructorId})
    MERGE (q)-[:FOR_CONSTRUCTOR]->(c)
    """

    run_batches(session, query, data)

    print("Qualifying relationships imported.")


    # PIT STOP RELATIONSHIPS

    rows = read_csv("pit_stops.csv")

    data = []

    for row in rows:

        race_id = convert_integer(row["raceId"])
        driver_id = convert_integer(row["driverId"])
        stop = convert_integer(row["stop"])

        data.append({
            "eventId": f"{race_id}:{driver_id}:{stop}",
            "raceId": race_id,
            "driverId": driver_id
        })

    query = """
    UNWIND $rows AS row
    MATCH (p:PitStop {eventId: row.eventId})
    MATCH (r:Race {raceId: row.raceId})
    MERGE (p)-[:FOR_RACE]->(r)
    """

    run_batches(session, query, data)

    query = """
    UNWIND $rows AS row
    MATCH (p:PitStop {eventId: row.eventId})
    MATCH (d:Driver {driverId: row.driverId})
    MERGE (p)-[:BY_DRIVER]->(d)
    """

    run_batches(session, query, data)

    print("PitStop relationships imported.")


# ============================================================
# 7. GRAPH VALIDATION
# ============================================================

def validate_graph(session):

    labels = [
        "Driver",
        "Constructor",
        "Circuit",
        "Season",
        "Status",
        "Race",
        "Result",
        "Qualifying",
        "PitStop"
    ]

    total_nodes = 0

    print("\n========== NODE COUNTS ==========")

    for label in labels:

        query = f"MATCH (n:{label}) RETURN count(n) AS total"

        count = session.run(query).single()["total"]

        total_nodes += count

        print(f"{label}: {count}")

    result = session.run(
        "MATCH ()-[r]->() RETURN count(r) AS total"
    ).single()

    total_relationships = result["total"]

    print("\n========== FINAL TOTALS ==========")
    print("Total nodes:", total_nodes)
    print("Total relationships:", total_relationships)

    print("\nExpected nodes: 51113")
    print("Expected relationships: 163510")

    if total_nodes == 51113:
        print("Node count: CORRECT")
    else:
        print("Node count: CHECK REQUIRED")

    if total_relationships == 163510:
        print("Relationship count: CORRECT")
    else:
        print("Relationship count: CHECK REQUIRED")


# ============================================================
# 8. MAIN PROGRAM
# ============================================================

def main():

    session_options = {"database": DATABASE} if DATABASE else {}

    with driver_connection.session(**session_options) as session:

        driver_connection.verify_connectivity()

        print("\nConnected successfully to Neo4j Aura!")

        # Create constraints
        create_constraints(session)

        # Entity nodes must exist first
        print("\n========== ENTITY NODES ==========")

        import_drivers(session)
        import_constructors(session)
        import_circuits(session)
        import_seasons(session)
        import_status(session)
        import_races(session)

        # Fact nodes
        print("\n========== FACT NODES ==========")

        import_results(session)
        import_qualifying(session)
        import_pit_stops(session)

        # Relationships
        print("\n========== RELATIONSHIPS ==========")

        import_relationships(session)

        # Validate graph
        validate_graph(session)


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("\nIMPORT FAILED:")
        print(type(error).__name__, error)
        raise

    finally:
        driver_connection.close()
