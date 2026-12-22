from datetime import date, datetime

from adapters.repositories.alarm_repository import AlarmRepository
from adapters.repositories.insight_repository import InsightRepository
from core.domain.dtos.alarms_dto import AlarmPointDto
from core.domain.dtos.period_dto import PeriodDto
from tests.support.fake_engine import build_fake_engine, last_params

DAY = date(2026, 11, 1)
MOMENT = datetime(2026, 11, 1, 8)
PERIOD = PeriodDto(DAY, date(2026, 11, 30))


def test_should_map_flow_and_components() -> None:
    link = {"mixer": "MT-1", "machine": "VICK", "batches": 1, "sand_kg": 500.0}
    point = {"bucket": DAY, "machine": "VICK", "component": "coal", "total": 1.5}
    engine = build_fake_engine([link], [point])
    repository = InsightRepository(engine)

    assert repository.find_flow(PERIOD, (), ())[0].sand_kg == 500
    assert repository.find_component_points(PERIOD, "week", ("VICK",), ())[0].total == 1.5
    assert last_params(engine)["granularity"] == "week"


def test_should_map_pace_and_recipes() -> None:
    assert InsightRepository(build_fake_engine([], [], [], [])).find_pace(PERIOD, ()).cells == ()
    change = {
        "changed_at": MOMENT,
        "recipe": "R",
        "mixer": "MT-1",
        "parameter": "sand",
        "before": 500.0,
        "after": 485.0,
    }
    recipes = InsightRepository(build_fake_engine([], [change])).find_recipes(PERIOD, (), ())
    assert recipes.changes[0].after == 485


def test_should_map_alarms() -> None:
    totals = {"faults": 1, "warnings": 2, "flickers": 3, "fault_minutes": 4.0}
    point = {"bucket": DAY, "faults": 1, "warnings": 0, "fault_minutes": 2.0}
    engine = build_fake_engine([totals], [], [], [], [], [point])
    repository = AlarmRepository(engine)

    assert repository.find_totals(PERIOD, ()).flickers == 3
    assert repository.find_areas(PERIOD) == []
    assert repository.find_ranking(PERIOD, ()) == []
    assert repository.find_cells(PERIOD, ()) == []
    assert repository.find_open(PERIOD, ()) == []
    assert repository.find_points(PERIOD, "day", ("VICK",), "TAG") == [AlarmPointDto(DAY, 1, 0, 2)]
    assert (last_params(engine)["areas"], last_params(engine)["tag"]) == (["VICK"], "TAG")
