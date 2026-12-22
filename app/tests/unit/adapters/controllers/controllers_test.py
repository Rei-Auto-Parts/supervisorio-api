from datetime import date
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from adapters.controllers.batches_controller import BatchesController
from adapters.controllers.consumption_controller import ConsumptionController
from adapters.controllers.dosing_controller import DosingController
from adapters.controllers.options_controller import OptionsController
from adapters.controllers.sync_status_controller import SyncStatusController
from core.domain.dtos.batches_page_dto import BatchesPageDto
from core.domain.dtos.consumption_series_dto import ConsumptionSeriesDto
from core.domain.dtos.consumption_summary_dto import ConsumptionSummaryDto
from core.domain.dtos.dosing_series_dto import DosingSeriesDto
from core.domain.dtos.dosing_summary_dto import DosingSummaryDto
from core.domain.dtos.options_dto import OptionsDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.period_totals_dto import PeriodTotalsDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.dtos.sync_status_dto import SyncStatusDto
from core.domain.errors.component_not_found_error import ComponentNotFoundError
from core.domain.errors.too_many_buckets_error import TooManyBucketsError
from infra.api.api_router import HasRouter, build_api_router
from infra.api.api_server import create_app
from tests.support.query_params import NOVEMBER_QUERY

PERIOD = PeriodDto(date(2026, 11, 1), date(2026, 11, 30))


def client_of(controller: HasRouter) -> TestClient:
    return TestClient(create_app(build_api_router(controller)))


def test_should_answer_options_and_sync_status() -> None:
    # Arrange
    options, sync = MagicMock(), MagicMock()
    options.execute.return_value = OptionsDto(None, None, (), ("MT-1",))
    sync.execute.return_value = SyncStatusDto("unknown", None, ())

    # Act
    options_body = client_of(OptionsController(options)).get("/api/options").json()
    sync_body = client_of(SyncStatusController(sync)).get("/api/sync-status").json()

    # Assert
    assert options_body["mixers"] == ["MT-1"]
    assert sync_body == {"state": "unknown", "last_success_at": None, "tables": []}


def test_should_pass_period_and_repeated_filters_to_consumption() -> None:
    # Arrange
    summary, series = MagicMock(), MagicMock()
    totals = PeriodTotalsDto(PERIOD, 0, ())
    summary.execute.return_value = ConsumptionSummaryDto(totals, totals, False)
    series.execute.return_value = ConsumptionSeriesDto("month", ())
    client = client_of(ConsumptionController(summary, series))
    params = {**NOVEMBER_QUERY, "machine": ["VICK", "FBO"], "mixer": "MT-1"}

    # Act
    summary_response = client.get("/api/consumption/summary", params=params)
    client.get("/api/consumption/series", params={**params, "granularity": "month"})

    # Assert
    selection = ProductionFilterDto(("VICK", "FBO"), ("MT-1",))
    assert summary_response.json()["comparable"] is False
    summary.execute.assert_called_once_with(PERIOD, selection)
    series.execute.assert_called_once_with(PERIOD, selection, "month")


def test_should_default_dosing_series_to_sand() -> None:
    # Arrange
    summary, series = MagicMock(), MagicMock()
    summary.execute.return_value = DosingSummaryDto(PERIOD, PERIOD, (), ())
    series.execute.return_value = DosingSeriesDto("day", ())
    client = client_of(DosingController(summary, series))

    # Act
    responses = [
        client.get(f"/api/dosing/{path}", params=NOVEMBER_QUERY) for path in ("summary", "series")
    ]

    # Assert
    assert [response.status_code for response in responses] == [200, 200]
    series.execute.assert_called_once_with(PERIOD, ProductionFilterDto(), "sand", None)


def test_should_translate_domain_errors_into_http() -> None:
    # Arrange
    use_case = MagicMock()
    use_case.execute.side_effect = [
        ComponentNotFoundError("x"),
        TooManyBucketsError(400),
        TooManyBucketsError(400),
    ]
    dosing = client_of(DosingController(MagicMock(), use_case))
    consumption = client_of(ConsumptionController(MagicMock(), use_case))

    # Act
    statuses = [
        dosing.get("/api/dosing/series", params=NOVEMBER_QUERY).status_code,
        dosing.get("/api/dosing/series", params=NOVEMBER_QUERY).status_code,
        consumption.get("/api/consumption/series", params=NOVEMBER_QUERY).status_code,
    ]

    # Assert
    assert statuses == [404, 422, 422]


def test_should_limit_the_page_size_of_batches() -> None:
    # Arrange
    use_case = MagicMock()
    use_case.execute.return_value = BatchesPageDto((), 0, 1, 50)
    client = client_of(BatchesController(use_case))

    # Act
    ok = client.get("/api/batches", params=NOVEMBER_QUERY)
    too_big = client.get("/api/batches", params={**NOVEMBER_QUERY, "page_size": 201})
    backwards = client.get("/api/batches", params={"start": "2026-11-02", "end": "2026-11-01"})

    # Assert
    assert [ok.status_code, too_big.status_code, backwards.status_code] == [200, 422, 422]
    use_case.execute.assert_called_once_with(PERIOD, ProductionFilterDto(), 1, 50)
