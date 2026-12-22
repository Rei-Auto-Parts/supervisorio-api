from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from tests.support.source_tables_fixture import insert_alarm, insert_batch, insert_molds

NOVEMBER = {"start": "2026-11-01", "end": "2026-11-30"}
FRIDAY = datetime(2026, 11, 27, 8)


def after(seconds: float) -> datetime:
    return FRIDAY + timedelta(seconds=seconds)


def test_should_show_where_the_sand_went(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_batch(engine, "MT-1", FRIDAY, p_areia_retorno=500)
    insert_batch(engine, "MT-1", FRIDAY, machine="VICK", p_areia_retorno=510)
    insert_batch(engine, "MT-2", FRIDAY, machine="VICK", p_areia_retorno=-3)

    # Act
    body = client.get("/api/flow", params=NOVEMBER).json()

    # Assert
    assert [(link["mixer"], link["machine"], link["sand_kg"]) for link in body] == [
        ("MT-1", "FBO-XII", 500),
        ("MT-1", "VICK", 510),
        ("MT-2", "VICK", 0),
    ]


def test_should_sum_components_and_fill_empty_days(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_batch(engine, "MT-1", FRIDAY, p_carvao=1.5)
    insert_batch(engine, "MT-2", FRIDAY, p_carvao=2)
    params = {"start": "2026-11-26", "end": "2026-11-27"}

    # Act
    body = client.get("/api/consumption/components", params=params).json()

    # Assert
    coal = [(p["bucket"], p["total"]) for p in body["points"] if p["component"] == "coal"]
    assert coal == [("2026-11-26", 0), ("2026-11-27", 3.5)]


def test_should_separate_rhythm_from_pauses(client: TestClient, engine: Engine) -> None:
    # Arrange: 40 s de ritmo, um intervalo de 10 min, um de 2 h e um de 5 h
    moments = [0, 40, 80, 120, 720, 760, 7960, 8000, 26000]
    insert_molds(engine, "FBO-XII", *(after(second) for second in moments))
    insert_alarm(engine, "FALHA CURTA FBO-XII", after(200), after(210))
    insert_alarm(engine, "FALHA LONGA FBO-XII", after(130), after(700))
    insert_alarm(engine, "AVISO", after(130), after(710), priority=0)

    # Act
    body = client.get("/api/production/pace", params=NOVEMBER).json()

    # Assert
    machine = body["machines"][0]
    assert machine["typical_interval_s"] == 40
    assert (machine["pauses"], machine["pause_minutes"]) == (2, 130)
    assert [(item["from_minutes"], item["pauses"]) for item in body["classes"]] == [
        (5, 1),
        (15, 0),
        (60, 1),
        (240, 1),
    ]
    assert [(item["minutes"], item["alarm"]) for item in body["longest"]] == [
        (120, None),
        (10, "FALHA LONGA FBO-XII"),
    ]


def test_should_average_molds_per_hour_by_weekday(client: TestClient, engine: Engine) -> None:
    # Arrange: duas sextas; a VICK grava dois registros por molde
    insert_molds(engine, "VICK", *(after(minute * 60) for minute in range(8)))
    insert_molds(engine, "VICK", FRIDAY - timedelta(days=7))

    # Act
    body = client.get("/api/production/pace", params=NOVEMBER).json()

    # Assert
    assert body["cells"] == [
        {"machine": "VICK", "weekday": 5, "hour": 8, "molds_per_hour": pytest.approx(9 / 2 / 2)}
    ]


def test_should_show_recipe_setup_and_what_changed(client: TestClient, engine: Engine) -> None:
    # Arrange: a outra receita no meio nao pode parecer ajuste
    insert_batch(engine, "MT-1", after(0), source_id=1)
    insert_batch(engine, "MT-1", after(60), source_id=2, receita="RECEITA VICK", r_bentonita=5)
    insert_batch(engine, "MT-1", after(120), source_id=3, r_areia_retorno=500, r_mistura_umida=80)
    insert_batch(engine, "MT-2", after(180), source_id=4)
    insert_batch(engine, "MT-2", after(240), source_id=5, receita=" ")

    # Act
    body = client.get("/api/recipes", params=NOVEMBER).json()

    # Assert
    assert [(item["recipe"], item["mixer"], item["batches"]) for item in body["recipes"]] == [
        ("RECEITA FBO-XII", "MT-1", 2),
        ("RECEITA FBO-XII", "MT-2", 1),
        ("RECEITA VICK", "MT-1", 1),
    ]
    assert (body["recipes"][0]["sand"], body["recipes"][0]["wet_mix_s"]) == (500, 80)
    changes = {item["parameter"]: (item["before"], item["after"]) for item in body["changes"]}
    assert changes == {"sand": (485, 500), "wet_mix": (60, 80)}


def test_should_answer_empty_when_the_plant_is_stopped(client: TestClient) -> None:
    # Act
    pace = client.get("/api/production/pace", params=NOVEMBER).json()
    recipes = client.get("/api/recipes", params=NOVEMBER).json()

    # Assert
    assert pace == {"machines": [], "cells": [], "classes": [], "longest": []}
    assert recipes == {"recipes": [], "changes": []}
