from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from tests.support.source_tables_fixture import insert_alarm

NOVEMBER = {"start": "2026-11-01", "end": "2026-11-30"}
FRIDAY = datetime(2026, 11, 27, 8)
MINUTE = timedelta(minutes=1)


def test_should_count_each_alarm_once_and_set_flickers_apart(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    insert_alarm(engine, "FALHA ESTEIRA DO JATO DA FBO-XII", FRIDAY, FRIDAY + 3 * MINUTE)
    insert_alarm(engine, "NÍVEL ALTO SILO 1", FRIDAY, FRIDAY + MINUTE, priority=0)
    insert_alarm(engine, "DISJUNTOR Q41", FRIDAY, FRIDAY)
    insert_alarm(engine, "DISJUNTOR Q41", FRIDAY, FRIDAY)
    insert_alarm(engine, "FALHA ANTIGA", FRIDAY - 40 * 24 * 60 * MINUTE)

    # Act
    body = client.get("/api/alarms", params=NOVEMBER).json()

    # Assert
    current = body["current"]
    assert (current["faults"], current["warnings"], current["flickers"]) == (1, 1, 2)
    assert current["fault_minutes"] == 3
    assert body["previous"]["faults"] == 1
    assert [item["message"] for item in body["ranking"]] == [
        "FALHA ESTEIRA DO JATO DA FBO-XII",
        "NÍVEL ALTO SILO 1",
    ]
    assert body["cells"] == [{"weekday": 5, "hour": 8, "faults": 1}]


def test_should_group_by_area_and_filter_by_it(client: TestClient, engine: Engine) -> None:
    # Arrange
    messages = {
        "TAMPA DO MISTURADOR MT-2 ABERTA": "Misturador MT-2",
        "AGITADOR DO MISTURADOR MT-1": "Misturador MT-1",
        "ELEVADOR EC-3 AREIA DE RETORNO VICK": "VICK",
        "JATO DA FBO-XII": "FBO-XII",
        "TORRE DA MOLDADORA FBO": "FBO",
        "ROSCA DOSADORA RD-3 CARVÃO": "Dosagem",
        "CORREIA TC-1 AREIA PREPARADA": "Areia preparada",
        "NÍVEL ALTO SILO 1": "Areia de retorno",
        "EMERGÊNCIA": "Outros",
    }
    for message in messages:
        insert_alarm(engine, message, FRIDAY, FRIDAY + MINUTE)

    # Act
    everything = client.get("/api/alarms", params=NOVEMBER).json()
    vick = client.get("/api/alarms", params={**NOVEMBER, "area": "VICK"}).json()

    # Assert
    assert {item["area"] for item in everything["areas"]} == set(messages.values())
    assert {item["message"]: item["area"] for item in everything["ranking"]} == messages
    assert vick["current"]["faults"] == 1
    assert len(vick["areas"]) == len(messages)


def test_should_list_as_open_only_when_the_last_one_did_not_end(
    client: TestClient, engine: Engine
) -> None:
    # Arrange
    insert_alarm(engine, "VOLTOU", FRIDAY)
    insert_alarm(engine, "VOLTOU", FRIDAY + MINUTE, FRIDAY + 2 * MINUTE)
    insert_alarm(engine, "BATERIA", FRIDAY)

    # Act
    body = client.get("/api/alarms", params=NOVEMBER).json()

    # Assert
    assert [item["message"] for item in body["open"]] == ["BATERIA"]


def test_should_follow_one_alarm_over_time(client: TestClient, engine: Engine) -> None:
    # Arrange
    insert_alarm(engine, "A", FRIDAY, FRIDAY + 2 * MINUTE, tag="TAG_A")
    insert_alarm(engine, "B", FRIDAY, FRIDAY + MINUTE, tag="TAG_B")
    params = {"start": "2026-11-26", "end": "2026-11-27"}

    # Act
    both = client.get("/api/alarms/series", params=params).json()
    one = client.get("/api/alarms/series", params={**params, "tag": "TAG_A"}).json()

    # Assert
    assert [point["faults"] for point in both["points"]] == [0, 2]
    assert one["points"][1] == {
        "bucket": "2026-11-27",
        "faults": 1,
        "warnings": 0,
        "fault_minutes": 2,
    }
