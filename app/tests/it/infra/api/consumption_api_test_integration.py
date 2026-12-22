from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from tests.support.source_tables_fixture import insert_batch, insert_molds

NOVEMBER = {"start": "2026-11-01", "end": "2026-11-30"}


def test_should_count_two_vick_records_as_one_mold(client: TestClient, engine: Engine) -> None:
    # Arrange
    moments = [datetime(2026, 11, 27, 8, minute) for minute in range(4)]
    insert_molds(engine, "VICK", *moments)
    insert_molds(engine, "FBO-XII", *moments)

    # Act
    body = client.get("/api/consumption/summary", params=NOVEMBER).json()

    # Assert
    molds = {item["machine"]: item["molds"] for item in body["current"]["machines"]}
    assert molds == {"FBO-XII": 4, "VICK": 2}


def test_should_include_last_minute_of_last_day_and_nothing_after(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    insert_molds(
        engine,
        "FBO-XII",
        datetime(2026, 10, 31, 23, 59, 59),
        datetime(2026, 11, 1),
        datetime(2026, 11, 30, 23, 59, 59),
        datetime(2026, 12, 1),
    )

    # Act
    body = client.get("/api/consumption/summary", params=NOVEMBER).json()

    # Assert
    assert body["current"]["machines"][0]["molds"] == 2
    assert body["previous"]["machines"][0]["molds"] == 1
    assert body["previous"]["period"] == {"start": "2026-10-01", "end": "2026-10-31"}


def test_should_ignore_impossible_sand_weight_but_count_the_batch(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    day = datetime(2026, 11, 27, 8)
    insert_batch(engine, "MT-1", day, p_areia_retorno=500)
    insert_batch(engine, "MT-2", day, p_areia_retorno=-2.2)

    # Act
    body = client.get("/api/consumption/summary", params=NOVEMBER).json()

    # Assert
    fbo = body["current"]["machines"][0]
    assert (fbo["batches"], fbo["sand_kg"]) == (2, 500)


def test_should_hide_inactive_machine_unless_asked_by_name(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    insert_batch(engine, "MT-1", datetime(2026, 11, 27, 8), machine="FBO")

    # Act
    default = client.get("/api/consumption/summary", params=NOVEMBER).json()
    asked = client.get("/api/consumption/summary", params={**NOVEMBER, "machine": "FBO"}).json()

    # Assert
    assert [item["machine"] for item in default["current"]["machines"]] == ["FBO-XII", "VICK"]
    assert sum(item["batches"] for item in default["current"]["machines"]) == 0
    assert asked["current"]["machines"][0]["batches"] == 1


def test_should_restrict_sand_to_the_mixer(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_batch(engine, "MT-1", datetime(2026, 11, 27, 8), p_areia_retorno=480)
    insert_batch(engine, "MT-2", datetime(2026, 11, 27, 8), p_areia_retorno=520)

    # Act
    body = client.get("/api/consumption/summary", params={**NOVEMBER, "mixer": "MT-2"}).json()

    # Assert
    assert body["current"]["machines"][0]["sand_kg"] == 520


def test_should_fill_days_without_production_with_zero(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_molds(engine, "FBO-XII", datetime(2026, 11, 2, 8), datetime(2026, 11, 4, 8))
    params = {"start": "2026-11-02", "end": "2026-11-04"}

    # Act
    body = client.get("/api/consumption/series", params=params).json()

    # Assert
    assert body["granularity"] == "day"
    assert [(point["bucket"], point["molds"]) for point in body["points"]] == [
        ("2026-11-02", 1),
        ("2026-11-03", 0),
        ("2026-11-04", 1),
    ]


def test_should_align_weeks_and_years_with_the_database(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_molds(engine, "FBO-XII", datetime(2026, 11, 1, 8), datetime(2026, 11, 2, 8))
    period = {"start": "2026-11-01", "end": "2026-11-02"}

    # Act
    by_unit = {
        unit: client.get("/api/consumption/series", params={**period, "granularity": unit}).json()
        for unit in ("week", "month", "year")
    }

    # Assert: 01/11/2026 e domingo, semana que comeca em 26/10
    points = {
        unit: [(point["bucket"], point["molds"]) for point in body["points"]]
        for unit, body in by_unit.items()
    }
    assert points == {
        "week": [("2026-10-26", 1), ("2026-11-02", 1)],
        "month": [("2026-11-01", 2)],
        "year": [("2026-01-01", 2)],
    }


def test_should_reject_bad_requests(client: TestClient) -> None:
    # Act
    reversed_period = client.get(
        "/api/consumption/summary", params={"start": "2026-11-30", "end": "2026-11-01"}
    )
    too_many = client.get(
        "/api/consumption/series",
        params={"start": "2020-01-01", "end": "2026-11-01", "granularity": "day"},
    )

    # Assert
    assert reversed_period.status_code == 422
    assert too_many.status_code == 422
