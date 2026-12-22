from datetime import date, datetime
from unittest.mock import MagicMock

import pytest

from core.application.get_dosing_summary_use_case import GetDosingSummaryUseCase
from core.application.get_options_use_case import GetOptionsUseCase
from core.application.get_sync_status_use_case import GetSyncStatusUseCase
from core.application.list_batches_use_case import ListBatchesUseCase
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.dtos.sync_table_dto import SyncTableDto

PERIOD = PeriodDto(date(2026, 11, 1), date(2026, 11, 30))
MOMENT = datetime(2026, 12, 22, 9, 48)


def test_should_return_options_from_the_repository() -> None:
    repository = MagicMock()
    assert GetOptionsUseCase(repository).execute() is repository.find_options.return_value


def test_should_compare_dosing_with_previous_month() -> None:
    # Arrange
    repository = MagicMock()
    repository.find_components.side_effect = [["now"], ["before"]]

    # Act
    result = GetDosingSummaryUseCase(repository).execute(PERIOD, ProductionFilterDto())

    # Assert
    assert (result.current, result.previous) == (("now",), ("before",))
    assert result.previous_period == PeriodDto(date(2026, 10, 1), date(2026, 10, 31))


def test_should_translate_page_into_offset() -> None:
    # Arrange
    repository = MagicMock()
    repository.find_batches.return_value = []
    repository.count_batches.return_value = 120

    # Act
    result = ListBatchesUseCase(repository).execute(PERIOD, ProductionFilterDto(), 3, 50)

    # Assert
    repository.find_batches.assert_called_once_with(PERIOD, (), (), limit=50, offset=100)
    assert (result.total, result.page, result.page_size) == (120, 3, 50)


@pytest.mark.parametrize(
    ("minutes", "state"),
    [((), "unknown"), ((5, 30), "ok"), ((5, 31), "delayed"), ((5, None), "delayed")],
)
def test_should_classify_the_sync(minutes, state) -> None:
    # Arrange
    repository = MagicMock()
    repository.find_tables.return_value = [
        SyncTableDto(str(index), MOMENT if value is not None else None, value, False)
        for index, value in enumerate(minutes)
    ]

    # Act
    result = GetSyncStatusUseCase(repository).execute()

    # Assert
    assert result.state == state
    assert result.last_success_at == (MOMENT if minutes else None)
