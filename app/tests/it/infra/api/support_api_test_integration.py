"""Filtros, bateladas, sincronizacao, saude e a garantia de que a API nao escreve na origem."""

import os
from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from infra.init.migration_init import run_migrations
from tests.support.source_tables_fixture import insert_batch, insert_molds, insert_sync_status


def test_should_read_dates_from_the_data(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_batch(engine, "MT-1", datetime(2022, 9, 7, 8))
    insert_molds(engine, "FBO-XII", datetime(2031, 1, 2, 8))

    # Act
    body = client.get("/api/options").json()

    # Assert
    assert (body["first_date"], body["last_date"]) == ("2022-09-07", "2031-01-02")
    assert {"name": "FBO", "active": False} in body["machines"]
    assert body["mixers"] == ["MT-1", "MT-2"]


def test_should_answer_empty_options_when_there_is_no_data(client: TestClient) -> None:
    # Act
    body = client.get("/api/options").json()

    # Assert
    assert (body["first_date"], body["last_date"]) == (None, None)


def test_should_page_batches_from_newest_to_oldest(client: TestClient, engine: Engine) -> None:
    # Arrange
    for hour in (8, 9, 10):
        insert_batch(engine, "MT-1", datetime(2026, 11, 27, hour), source_id=hour)
    params = {"start": "2026-11-27", "end": "2026-11-27", "page_size": 2}

    # Act
    first = client.get("/api/batches", params=params).json()
    second = client.get("/api/batches", params={**params, "page": 2}).json()

    # Assert
    assert [item["source_id"] for item in first["items"]] == [10, 9]
    assert [item["source_id"] for item in second["items"]] == [8]
    assert first["total"] == 3
    assert first["items"][0]["dextrin_target"] == 0.3
    assert first["items"][0]["started_at"] == "2026-11-27T10:00:00"


def test_should_tell_sync_state(client: TestClient, engine: Engine) -> None:
    # Act
    unknown = client.get("/api/sync-status").json()
    insert_sync_status(engine, "producao_mt1_db", 5)
    fresh = client.get("/api/sync-status").json()
    insert_sync_status(engine, "producao_mt2_db", 90, "falha em 10.0.0.1")
    delayed = client.get("/api/sync-status")

    # Assert
    assert unknown["state"] == "unknown"
    assert fresh["state"] == "ok"
    assert delayed.json()["state"] == "delayed"
    assert delayed.json()["tables"][1]["has_error"] is True
    assert "10.0.0.1" not in delayed.text


def test_should_treat_table_never_synced_as_delayed(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_sync_status(engine, "producao_mt1_db", None, "erro")

    # Act
    body = client.get("/api/sync-status").json()

    # Assert
    assert (body["state"], body["last_success_at"]) == ("delayed", None)


def test_should_answer_unknown_sync_when_status_table_is_missing(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    rename = "ALTER TABLE public.{} RENAME TO {}"
    with engine.begin() as connection:
        connection.execute(text(rename.format("sincronizacao_status", "guardada")))
    try:
        # Act
        body = client.get("/api/sync-status").json()
    finally:
        with engine.begin() as connection:
            connection.execute(text(rename.format("guardada", "sincronizacao_status")))

    # Assert
    assert body["state"] == "unknown"


def test_should_report_health(client: TestClient) -> None:
    assert client.get("/api/health").json() == {"api": "up", "database": "up"}


def test_should_not_touch_public_schema_when_migrating_again(engine: Engine) -> None:
    # Arrange
    insert_batch(engine, "MT-1", datetime(2026, 11, 27, 8))
    query = text("SELECT count(*) FROM public.producao_mt1_db")

    # Act
    run_migrations(os.environ["DATABASE_URL"])

    # Assert
    with engine.connect() as connection:
        assert connection.execute(query).scalar_one() == 1
