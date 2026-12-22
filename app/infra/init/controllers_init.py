from __future__ import annotations

from sqlalchemy import Engine

from adapters.controllers.alarms_controller import AlarmsController
from adapters.controllers.batches_controller import BatchesController
from adapters.controllers.consumption_controller import ConsumptionController
from adapters.controllers.dosing_controller import DosingController
from adapters.controllers.health_controller import HealthController
from adapters.controllers.insights_controller import InsightsController
from adapters.controllers.options_controller import OptionsController
from adapters.controllers.sync_status_controller import SyncStatusController
from adapters.repositories.alarm_repository import AlarmRepository
from adapters.repositories.batch_repository import BatchRepository
from adapters.repositories.database_health_repository import DatabaseHealthRepository
from adapters.repositories.dosing_repository import DosingRepository
from adapters.repositories.insight_repository import InsightRepository
from adapters.repositories.production_repository import ProductionRepository
from adapters.repositories.sync_status_repository import SyncStatusRepository
from core.application.check_health_use_case import CheckHealthUseCase
from core.application.get_alarm_series_use_case import GetAlarmSeriesUseCase
from core.application.get_alarms_use_case import GetAlarmsUseCase
from core.application.get_component_series_use_case import GetComponentSeriesUseCase
from core.application.get_consumption_series_use_case import GetConsumptionSeriesUseCase
from core.application.get_consumption_summary_use_case import GetConsumptionSummaryUseCase
from core.application.get_dosing_series_use_case import GetDosingSeriesUseCase
from core.application.get_dosing_summary_use_case import GetDosingSummaryUseCase
from core.application.get_flow_use_case import GetFlowUseCase
from core.application.get_options_use_case import GetOptionsUseCase
from core.application.get_production_pace_use_case import GetProductionPaceUseCase
from core.application.get_recipes_use_case import GetRecipesUseCase
from core.application.get_sync_status_use_case import GetSyncStatusUseCase
from core.application.list_batches_use_case import ListBatchesUseCase
from infra.api.api_router import HasRouter
from infra.tools.logger_tool import get_logger


def build_controllers(engine: Engine) -> tuple[HasRouter, ...]:
    """As rotas com as implementacoes reais. Os testes de integracao usam a mesma montagem."""
    production = ProductionRepository(engine)
    dosing = DosingRepository(engine)
    insight = InsightRepository(engine)
    alarm = AlarmRepository(engine)
    return (
        HealthController(
            CheckHealthUseCase(DatabaseHealthRepository(engine, get_logger("database")))
        ),
        SyncStatusController(GetSyncStatusUseCase(SyncStatusRepository(engine))),
        OptionsController(GetOptionsUseCase(production)),
        ConsumptionController(
            GetConsumptionSummaryUseCase(production), GetConsumptionSeriesUseCase(production)
        ),
        DosingController(GetDosingSummaryUseCase(dosing), GetDosingSeriesUseCase(dosing)),
        BatchesController(ListBatchesUseCase(BatchRepository(engine))),
        InsightsController(
            GetFlowUseCase(insight),
            GetComponentSeriesUseCase(insight),
            GetProductionPaceUseCase(insight),
            GetRecipesUseCase(insight),
        ),
        AlarmsController(GetAlarmsUseCase(alarm), GetAlarmSeriesUseCase(alarm)),
    )
