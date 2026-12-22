from datetime import date
from unittest.mock import MagicMock

import pytest

from core.application.get_consumption_series_use_case import GetConsumptionSeriesUseCase
from core.application.get_dosing_series_use_case import GetDosingSeriesUseCase
from core.domain.dtos.consumption_point_dto import ConsumptionPointDto
from core.domain.dtos.dosing_point_dto import DosingPointDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.errors.component_not_found_error import ComponentNotFoundError

FIRST, SECOND = date(2026, 11, 1), date(2026, 11, 2)
PERIOD = PeriodDto(FIRST, SECOND)


def test_should_fill_consumption_gap_with_zero() -> None:
    # Arrange
    repository = MagicMock()
    point = ConsumptionPointDto(SECOND, "VICK", 2, 1, 500)
    repository.find_points.return_value = [point]

    # Act
    result = GetConsumptionSeriesUseCase(repository).execute(PERIOD, ProductionFilterDto(), None)

    # Assert
    assert result.granularity == "day"
    assert result.points == (ConsumptionPointDto(FIRST, "VICK", 0, 0, 0), point)


def test_should_respect_the_requested_granularity() -> None:
    # Arrange
    repository = MagicMock()
    repository.find_points.return_value = []

    # Act
    result = GetConsumptionSeriesUseCase(repository).execute(PERIOD, ProductionFilterDto(), "year")

    # Assert
    assert (result.granularity, result.points) == ("year", ())


def test_should_fill_dosing_gap_with_null() -> None:
    # Arrange
    repository = MagicMock()
    point = DosingPointDto(SECOND, "MT-1", 3, 1.5)
    repository.find_points.return_value = [point]

    # Act
    result = GetDosingSeriesUseCase(repository).execute(PERIOD, ProductionFilterDto(), "sand", None)

    # Assert
    assert result.points == (DosingPointDto(FIRST, "MT-1", 0, None), point)


def test_should_refuse_unknown_component() -> None:
    # Arrange
    repository = MagicMock()
    repository.component_exists.return_value = False

    # Act / Assert
    with pytest.raises(ComponentNotFoundError):
        GetDosingSeriesUseCase(repository).execute(PERIOD, ProductionFilterDto(), "x", None)
