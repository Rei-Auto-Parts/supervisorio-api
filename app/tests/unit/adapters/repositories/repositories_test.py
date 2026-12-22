from dataclasses import fields
from datetime import date, datetime
from decimal import Decimal

from adapters.repositories.batch_repository import BatchRepository
from adapters.repositories.dosing_repository import DosingRepository
from adapters.repositories.production_repository import ProductionRepository
from adapters.repositories.sync_status_repository import SyncStatusRepository
from core.domain.dtos.batch_dto import BatchDto
from core.domain.dtos.consumption_point_dto import ConsumptionPointDto
from core.domain.dtos.dosing_point_dto import DosingPointDto
from core.domain.dtos.machine_dto import MachineDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.sync_table_dto import SyncTableDto
from tests.support.fake_engine import build_fake_engine, last_params

DAY = date(2026, 11, 1)
PERIOD = PeriodDto(DAY, date(2026, 11, 30))


def test_should_map_options() -> None:
    engine = build_fake_engine(
        [{"first_date": DAY, "last_date": DAY}], [{"name": "VICK", "active": True}]
    )

    result = ProductionRepository(engine).find_options()

    assert (result.first_date, result.machines) == (DAY, (MachineDto("VICK", True),))


def test_should_map_totals_and_send_the_selection() -> None:
    row = {"machine": "VICK", "molds": 2.0, "batches": 1, "sand_kg": 500.0}
    engine = build_fake_engine([row], 7)

    result = ProductionRepository(engine).find_totals(PERIOD, ("VICK",), ("MT-1",))

    assert (result.active_days, result.machines[0].molds) == (7, 2.0)
    assert last_params(engine)["machines"] == ["VICK"]
    assert last_params(engine)["mixers"] == ["MT-1"]


def test_should_map_consumption_points() -> None:
    row = {"bucket": DAY, "machine": "VICK", "molds": 2.0, "batches": 1, "sand_kg": 500.0}
    engine = build_fake_engine([row])

    result = ProductionRepository(engine).find_points(PERIOD, "month", (), ())

    assert result == [ConsumptionPointDto(DAY, "VICK", 2.0, 1, 500.0)]
    assert last_params(engine)["granularity"] == "month"


def test_should_map_dosing() -> None:
    component = {
        "component": "sand",
        "name": "Areia de retorno",
        "unit": "kg",
        "total": 1.0,
        "batches": 1,
        "ignored_readings": 0,
        "compared_batches": 1,
        "average_target": 1.0,
        "average_actual": 1.0,
        "deviation_pct": 0.0,
        "low_deviation_pct": 0.0,
        "high_deviation_pct": 0.0,
        "excess": 0.0,
    }
    point = {"bucket": DAY, "mixer": "MT-1", "compared_batches": 1, "deviation_pct": 0.5}
    repository = DosingRepository(build_fake_engine([component], [point], True))

    assert repository.find_components(PERIOD, (), ())[0].name == "Areia de retorno"
    assert repository.find_points(PERIOD, "day", "sand", (), ()) == [
        DosingPointDto(DAY, "MT-1", 1, 0.5)
    ]
    assert repository.component_exists("sand") is True


def test_should_turn_decimals_into_numbers() -> None:
    row = {field.name: None for field in fields(BatchDto)}
    row |= {"mixer": "MT-1", "sand_actual": Decimal("533.0"), "started_at": datetime(2026, 11, 1)}
    engine = build_fake_engine([row], 10)
    repository = BatchRepository(engine)

    batch = repository.find_batches(PERIOD, (), (), 50, 0)[0]

    assert (batch.sand_actual, type(batch.sand_actual)) == (533.0, float)
    assert repository.count_batches(PERIOD, (), ()) == 10


def test_should_read_sync_tables_only_when_they_exist() -> None:
    row = {"table": "t", "last_success_at": None, "minutes_since_success": 1, "has_error": False}

    assert SyncStatusRepository(build_fake_engine(False)).find_tables() == []
    assert SyncStatusRepository(build_fake_engine(True, [row])).find_tables() == [
        SyncTableDto("t", None, 1, False)
    ]
