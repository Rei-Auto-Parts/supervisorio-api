from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta

from core.domain.dtos.period_dto import PeriodDto
from core.domain.errors.invalid_period_error import InvalidPeriodError


def build_period(start: date, end: date) -> PeriodDto:
    if end < start:
        raise InvalidPeriodError
    return PeriodDto(start, end)


def previous_period(period: PeriodDto) -> PeriodDto:
    """Periodo de comparacao.

    Comecando no dia 1, recua em meses: novembro compara com outubro inteiro, e 1 a 22 de
    dezembro com 1 a 22 de novembro. Fora disso, recua a mesma quantidade de dias.
    """
    start, end = period.start, period.end
    if start.day != 1:
        days = (end - start).days + 1
        return PeriodDto(start - timedelta(days=days), start - timedelta(days=1))
    months = (end.year - start.year) * 12 + end.month - start.month + 1
    ends_month = end.day == monthrange(end.year, end.month)[1]
    return PeriodDto(_back(start, months, False), _back(end, months, ends_month))


def _back(day: date, months: int, to_month_end: bool) -> date:
    index = day.year * 12 + day.month - 1 - months
    year, month = index // 12, index % 12 + 1
    last = monthrange(year, month)[1]
    return date(year, month, last if to_month_end else min(day.day, last))
