from datetime import date
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from adapters.controllers.alarms_controller import AlarmsController
from adapters.controllers.insights_controller import InsightsController
from core.domain.dtos.alarms_dto import AlarmsDto, AlarmSeriesDto, AlarmTotalsDto
from core.domain.dtos.component_series_dto import ComponentSeriesDto
from core.domain.dtos.flow_link_dto import FlowLinkDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_pace_dto import ProductionPaceDto
from core.domain.dtos.recipes_dto import RecipesDto
from core.domain.errors.too_many_buckets_error import TooManyBucketsError
from infra.api.api_router import build_api_router
from infra.api.api_server import create_app
from tests.support.query_params import NOVEMBER_QUERY

PERIOD = PeriodDto(date(2026, 11, 1), date(2026, 11, 30))


def test_should_answer_every_insight() -> None:
    flow, components, pace, recipes = MagicMock(), MagicMock(), MagicMock(), MagicMock()
    flow.execute.return_value = (FlowLinkDto("MT-1", "VICK", 1, 500),)
    components.execute.return_value = ComponentSeriesDto("day", ())
    pace.execute.return_value = ProductionPaceDto((), (), (), ())
    recipes.execute.return_value = RecipesDto((), ())
    client = TestClient(
        create_app(build_api_router(InsightsController(flow, components, pace, recipes)))
    )

    paths = ("flow", "consumption/components", "production/pace", "recipes")
    responses = [client.get(f"/api/{path}", params=NOVEMBER_QUERY) for path in paths]

    assert [response.status_code for response in responses] == [200] * 4
    assert responses[0].json()[0]["sand_kg"] == 500


def test_should_pass_area_and_tag_to_alarms() -> None:
    alarms, series = MagicMock(), MagicMock()
    totals = AlarmTotalsDto(PERIOD, 0, 0, 0, 0)
    alarms.execute.return_value = AlarmsDto(totals, totals, (), (), (), ())
    series.execute.return_value = AlarmSeriesDto("month", ())
    client = TestClient(create_app(build_api_router(AlarmsController(alarms, series))))
    params = {**NOVEMBER_QUERY, "area": ["VICK", "FBO-XII"]}

    assert client.get("/api/alarms", params=params).status_code == 200
    client.get("/api/alarms/series", params={**params, "tag": "T", "granularity": "month"})

    alarms.execute.assert_called_once_with(PERIOD, ("VICK", "FBO-XII"))
    series.execute.assert_called_once_with(PERIOD, ("VICK", "FBO-XII"), "month", "T")


def test_should_refuse_too_many_points() -> None:
    failing = MagicMock()
    failing.execute.side_effect = TooManyBucketsError(400)
    other = MagicMock()
    router = build_api_router(
        InsightsController(other, failing, other, other), AlarmsController(other, failing)
    )
    client = TestClient(create_app(router))

    paths = ("consumption/components", "alarms/series")
    assert [client.get(f"/api/{path}", params=NOVEMBER_QUERY).status_code for path in paths] == [
        422,
        422,
    ]
