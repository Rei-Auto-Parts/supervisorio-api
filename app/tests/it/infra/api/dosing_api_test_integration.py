from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from tests.support.source_tables_fixture import insert_batch

NOVEMBER = {"start": "2026-11-01", "end": "2026-11-30"}


def test_should_compare_only_batches_with_recipe(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_batch(engine, "MT-1", datetime(2026, 11, 27, 8), p_areia_retorno=533)
    insert_batch(engine, "MT-1", datetime(2026, 11, 27, 9), p_areia_retorno=485)
    insert_batch(
        engine, "MT-2", datetime(2026, 11, 27, 9), p_areia_retorno=600, r_areia_retorno=None
    )

    # Act
    body = client.get("/api/dosing/summary", params=NOVEMBER).json()

    # Assert
    sand = body["current"][0]
    assert (sand["component"], sand["name"]) == ("sand", "Areia de retorno")
    assert (sand["batches"], sand["compared_batches"]) == (3, 2)
    assert sand["total"] == 1618
    assert sand["excess"] == 48
    assert sand["deviation_pct"] == pytest.approx(48 / 970 * 100)
    assert sand["low_deviation_pct"] < sand["high_deviation_pct"]


def test_should_ignore_impossible_readings_and_say_how_many(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    insert_batch(engine, "MT-1", datetime(2026, 11, 27, 8), p_carvao=56.8)
    insert_batch(engine, "MT-1", datetime(2026, 11, 27, 9), p_carvao=1.5)

    # Act
    body = client.get("/api/dosing/summary", params=NOVEMBER).json()

    # Assert
    coal = next(item for item in body["current"] if item["component"] == "coal")
    assert (coal["total"], coal["ignored_readings"], coal["deviation_pct"]) == (1.5, 1, 0)


def test_should_list_every_component_when_period_is_empty(client: TestClient) -> None:
    # Act
    body = client.get("/api/dosing/summary", params=NOVEMBER).json()

    # Assert
    assert [item["component"] for item in body["current"]] == [
        "sand",
        "bentonite",
        "imported_bentonite",
        "coal",
        "dextrin",
        "water",
    ]
    assert all(item["deviation_pct"] is None for item in body["current"])


def test_should_split_series_by_mixer_and_keep_gaps_null(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    insert_batch(engine, "MT-1", datetime(2026, 11, 2, 8), p_areia_retorno=533.5)
    insert_batch(engine, "MT-2", datetime(2026, 11, 3, 8), p_areia_retorno=485)
    params = {"start": "2026-11-02", "end": "2026-11-03"}

    # Act
    body = client.get("/api/dosing/series", params=params).json()

    # Assert
    points = {(point["bucket"], point["mixer"]): point["deviation_pct"] for point in body["points"]}
    assert points[("2026-11-02", "MT-1")] == pytest.approx(10)
    assert points[("2026-11-02", "MT-2")] is None
    assert points[("2026-11-03", "MT-2")] == 0


def test_should_reject_unknown_component_and_too_many_points(client: TestClient) -> None:
    # Act
    unknown = client.get("/api/dosing/series", params={**NOVEMBER, "component": "x"})
    too_many = client.get(
        "/api/dosing/series",
        params={"start": "2020-01-01", "end": "2026-11-01", "granularity": "day"},
    )

    # Assert
    assert (unknown.status_code, too_many.status_code) == (404, 422)
