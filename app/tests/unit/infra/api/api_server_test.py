from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from adapters.controllers.options_controller import OptionsController
from infra.api.api_router import build_api_router
from infra.api.api_server import create_app
from infra.init.controllers_init import build_controllers


def test_should_answer_503_without_leaking_the_connection_string() -> None:
    # Arrange
    use_case = MagicMock()
    use_case.execute.side_effect = OperationalError("senha-secreta", None, Exception("host"))
    client = TestClient(create_app(build_api_router(OptionsController(use_case))))

    # Act
    response = client.get("/api/options")

    # Assert
    assert response.status_code == 503
    assert "senha-secreta" not in response.text


def test_should_publish_every_route_under_api() -> None:
    # Act
    app = create_app(build_api_router(*build_controllers(MagicMock())))

    # Assert
    assert set(app.openapi()["paths"]) == {
        "/api/health",
        "/api/sync-status",
        "/api/options",
        "/api/consumption/summary",
        "/api/consumption/series",
        "/api/dosing/summary",
        "/api/dosing/series",
        "/api/batches",
        "/api/flow",
        "/api/consumption/components",
        "/api/production/pace",
        "/api/recipes",
        "/api/alarms",
        "/api/alarms/series",
    }
