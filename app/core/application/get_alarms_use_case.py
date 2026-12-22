from __future__ import annotations

from core.domain.dtos.alarms_dto import AlarmsDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.models.period_model import previous_period
from interfaces.adapters.repositories.i_alarm_repository import IAlarmRepository


class GetAlarmsUseCase:
    def __init__(self, alarm_repository: IAlarmRepository) -> None:
        self._alarm_repository = alarm_repository

    def execute(self, period: PeriodDto, areas: tuple[str, ...]) -> AlarmsDto:
        repository = self._alarm_repository
        return AlarmsDto(
            current=repository.find_totals(period, areas),
            previous=repository.find_totals(previous_period(period), areas),
            areas=tuple(repository.find_areas(period)),
            ranking=tuple(repository.find_ranking(period, areas)),
            cells=tuple(repository.find_cells(period, areas)),
            open=tuple(repository.find_open(period, areas)),
        )
