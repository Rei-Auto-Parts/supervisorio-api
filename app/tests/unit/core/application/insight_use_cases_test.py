from datetime import date
from unittest.mock import MagicMock

from core.application.get_alarm_series_use_case import GetAlarmSeriesUseCase
from core.application.get_alarms_use_case import GetAlarmsUseCase
from core.application.get_component_series_use_case import GetComponentSeriesUseCase
from core.application.get_flow_use_case import GetFlowUseCase
from core.application.get_production_pace_use_case import GetProductionPaceUseCase
from core.application.get_recipes_use_case import GetRecipesUseCase
from core.domain.dtos.alarms_dto import AlarmPointDto
from core.domain.dtos.component_series_dto import ComponentPointDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto

FIRST, SECOND = date(2026, 11, 1), date(2026, 11, 2)
PERIOD = PeriodDto(FIRST, SECOND)
SELECTION = ProductionFilterDto(("VICK",), ("MT-1",))


def test_should_fill_component_gaps_with_zero() -> None:
    repository = MagicMock()
    point = ComponentPointDto(SECOND, "VICK", "coal", 3.5)
    repository.find_component_points.return_value = [point]

    result = GetComponentSeriesUseCase(repository).execute(PERIOD, SELECTION, None)

    assert result.points == (ComponentPointDto(FIRST, "VICK", "coal", 0), point)


def test_should_fill_alarm_gaps_with_zero() -> None:
    repository = MagicMock()
    point = AlarmPointDto(SECOND, 1, 2, 3)
    repository.find_points.return_value = [point]

    result = GetAlarmSeriesUseCase(repository).execute(PERIOD, ("VICK",), "day", "TAG")

    assert result.points == (AlarmPointDto(FIRST, 0, 0, 0), point)
    repository.find_points.assert_called_once_with(PERIOD, "day", ("VICK",), "TAG")


def test_should_compare_alarms_with_the_previous_period() -> None:
    repository = MagicMock()
    for name in ("find_areas", "find_ranking", "find_cells", "find_open"):
        getattr(repository, name).return_value = []
    november = PeriodDto(date(2026, 11, 1), date(2026, 11, 30))

    GetAlarmsUseCase(repository).execute(november, ())

    periods = [call.args[0] for call in repository.find_totals.call_args_list]
    assert periods == [november, PeriodDto(date(2026, 10, 1), date(2026, 10, 31))]


def test_should_pass_the_selection_through() -> None:
    repository = MagicMock()
    repository.find_flow.return_value = ["link"]

    assert GetFlowUseCase(repository).execute(PERIOD, SELECTION) == ("link",)
    GetProductionPaceUseCase(repository).execute(PERIOD, SELECTION)
    GetRecipesUseCase(repository).execute(PERIOD, SELECTION)

    repository.find_flow.assert_called_once_with(PERIOD, ("VICK",), ("MT-1",))
    repository.find_pace.assert_called_once_with(PERIOD, ("VICK",))
    repository.find_recipes.assert_called_once_with(PERIOD, ("VICK",), ("MT-1",))
