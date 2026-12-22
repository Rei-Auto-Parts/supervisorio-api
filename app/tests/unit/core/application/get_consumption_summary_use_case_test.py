from datetime import date
from unittest.mock import MagicMock

import pytest

from core.application.get_consumption_summary_use_case import GetConsumptionSummaryUseCase
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.period_totals_dto import PeriodTotalsDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto

PERIOD = PeriodDto(date(2026, 11, 1), date(2026, 11, 30))
BEFORE = PeriodDto(date(2026, 10, 1), date(2026, 10, 31))


@pytest.mark.parametrize(
    ("current_days", "previous_days", "comparable"),
    [(20, 22, True), (20, 10, True), (20, 9, False), (0, 0, False), (0, 5, True)],
)
def test_should_say_if_previous_period_is_a_fair_base(
    current_days, previous_days, comparable
) -> None:
    # Arrange
    repository = MagicMock()
    repository.find_totals.side_effect = [
        PeriodTotalsDto(PERIOD, current_days, ()),
        PeriodTotalsDto(BEFORE, previous_days, ()),
    ]

    # Act
    result = GetConsumptionSummaryUseCase(repository).execute(
        PERIOD, ProductionFilterDto(("VICK",), ("MT-1",))
    )

    # Assert
    assert result.comparable is comparable
    assert [call.args for call in repository.find_totals.call_args_list] == [
        (PERIOD, ("VICK",), ("MT-1",)),
        (BEFORE, ("VICK",), ("MT-1",)),
    ]
