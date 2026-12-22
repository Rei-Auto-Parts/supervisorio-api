from __future__ import annotations

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.alarms_dto import AlarmPointDto, AlarmSeriesDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.models.bucket_model import choose_granularity, list_buckets
from interfaces.adapters.repositories.i_alarm_repository import IAlarmRepository


class GetAlarmSeriesUseCase:
    def __init__(self, alarm_repository: IAlarmRepository) -> None:
        self._alarm_repository = alarm_repository

    def execute(
        self,
        period: PeriodDto,
        areas: tuple[str, ...],
        granularity: Granularity | None,
        tag: str | None,
    ) -> AlarmSeriesDto:
        chosen = granularity or choose_granularity(period)
        buckets = list_buckets(period, chosen)
        found = self._alarm_repository.find_points(period, chosen, areas, tag)
        by_bucket = {point.bucket: point for point in found}
        return AlarmSeriesDto(
            chosen,
            tuple(by_bucket.get(bucket, AlarmPointDto(bucket, 0, 0, 0)) for bucket in buckets),
        )
