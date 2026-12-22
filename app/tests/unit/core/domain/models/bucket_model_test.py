from datetime import date

import pytest

from core.domain.dtos.period_dto import PeriodDto
from core.domain.errors.too_many_buckets_error import TooManyBucketsError
from core.domain.models.bucket_model import choose_granularity, list_buckets


@pytest.mark.parametrize(
    ("end", "expected"),
    [
        (date(2026, 1, 31), "day"),
        (date(2026, 6, 30), "week"),
        (date(2026, 12, 31), "month"),
        (date(2036, 12, 31), "year"),
    ],
)
def test_should_choose_granularity_by_period_size(end, expected) -> None:
    assert choose_granularity(PeriodDto(date(2026, 1, 1), end)) == expected


@pytest.mark.parametrize(
    ("granularity", "expected"),
    [
        ("week", [date(2026, 12, 28), date(2027, 1, 4)]),
        ("month", [date(2026, 12, 1), date(2027, 1, 1)]),
        ("year", [date(2026, 1, 1), date(2027, 1, 1)]),
    ],
)
def test_should_cross_the_year(granularity, expected) -> None:
    period = PeriodDto(date(2026, 12, 31), date(2027, 1, 5))
    assert list_buckets(period, granularity) == expected


def test_should_list_every_day() -> None:
    period = PeriodDto(date(2028, 2, 28), date(2028, 3, 1))
    assert list_buckets(period, "day") == [
        date(2028, 2, 28),
        date(2028, 2, 29),
        date(2028, 3, 1),
    ]


def test_should_refuse_too_many_points() -> None:
    with pytest.raises(TooManyBucketsError):
        list_buckets(PeriodDto(date(2020, 1, 1), date(2026, 1, 1)), "day")
