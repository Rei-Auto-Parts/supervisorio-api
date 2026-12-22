from datetime import date

import pytest

from core.domain.dtos.period_dto import PeriodDto
from core.domain.errors.invalid_period_error import InvalidPeriodError
from core.domain.models.period_model import build_period, previous_period


@pytest.mark.parametrize(
    ("start", "end", "expected_start", "expected_end"),
    [
        # mes cheio compara com o mes anterior cheio, mesmo com outro numero de dias
        ((2026, 11, 1), (2026, 11, 30), (2026, 10, 1), (2026, 10, 31)),
        ((2026, 3, 1), (2026, 3, 31), (2026, 2, 1), (2026, 2, 28)),
        # mes em andamento compara com os mesmos dias
        ((2026, 12, 1), (2026, 12, 22), (2026, 11, 1), (2026, 11, 22)),
        ((2026, 3, 1), (2026, 3, 30), (2026, 2, 1), (2026, 2, 28)),
        # trimestre e ano
        ((2026, 9, 1), (2026, 11, 30), (2026, 6, 1), (2026, 8, 31)),
        ((2027, 1, 1), (2027, 12, 31), (2026, 1, 1), (2026, 12, 31)),
        ((2028, 1, 1), (2028, 2, 29), (2027, 11, 1), (2027, 12, 31)),
        # dias corridos
        ((2026, 11, 21), (2026, 11, 27), (2026, 11, 14), (2026, 11, 20)),
        ((2026, 11, 27), (2026, 11, 27), (2026, 11, 26), (2026, 11, 26)),
    ],
)
def test_should_find_the_period_to_compare(start, end, expected_start, expected_end) -> None:
    # Act
    result = previous_period(PeriodDto(date(*start), date(*end)))

    # Assert
    assert result == PeriodDto(date(*expected_start), date(*expected_end))


def test_should_reject_period_that_ends_before_it_starts() -> None:
    with pytest.raises(InvalidPeriodError):
        build_period(date(2026, 11, 2), date(2026, 11, 1))


def test_should_accept_single_day() -> None:
    day = date(2026, 11, 2)
    assert build_period(day, day) == PeriodDto(day, day)
