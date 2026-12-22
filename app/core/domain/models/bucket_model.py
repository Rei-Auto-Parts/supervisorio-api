from __future__ import annotations

from datetime import date, timedelta

from core.domain.constants.granularity_constants import (
    MAX_BUCKETS,
    MAX_DAYS_BY_DAY,
    MAX_DAYS_BY_MONTH,
    MAX_DAYS_BY_WEEK,
    Granularity,
)
from core.domain.dtos.period_dto import PeriodDto
from core.domain.errors.too_many_buckets_error import TooManyBucketsError


def choose_granularity(period: PeriodDto) -> Granularity:
    """Dia, semana, mes ou ano conforme o tamanho do periodo, para o grafico seguir legivel."""
    days = (period.end - period.start).days + 1
    if days <= MAX_DAYS_BY_DAY:
        return "day"
    if days <= MAX_DAYS_BY_WEEK:
        return "week"
    return "month" if days <= MAX_DAYS_BY_MONTH else "year"


def list_buckets(period: PeriodDto, granularity: Granularity) -> list[date]:
    """Todos os pontos do eixo, inclusive os sem producao. Igual ao `date_trunc` do Postgres."""
    buckets = []
    current = _truncate(period.start, granularity)
    while current <= period.end:
        buckets.append(current)
        if len(buckets) > MAX_BUCKETS:
            raise TooManyBucketsError(MAX_BUCKETS)
        current = _next(current, granularity)
    return buckets


def _truncate(day: date, granularity: Granularity) -> date:
    if granularity == "week":
        return day - timedelta(days=day.weekday())
    if granularity == "month":
        return day.replace(day=1)
    return day.replace(month=1, day=1) if granularity == "year" else day


def _next(bucket: date, granularity: Granularity) -> date:
    if granularity == "month":
        return (bucket + timedelta(days=32)).replace(day=1)
    if granularity == "year":
        return bucket.replace(year=bucket.year + 1)
    return bucket + timedelta(days=7 if granularity == "week" else 1)
