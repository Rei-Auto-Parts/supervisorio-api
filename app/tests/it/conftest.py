import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from infra.api.api_router import build_api_router
from infra.api.api_server import create_app
from infra.init.controllers_init import build_controllers
from tests.support.source_tables_fixture import build_test_engine, clear_source_tables


@pytest.fixture(scope="session")
def session_engine() -> Engine:
    return build_test_engine(os.environ["DATABASE_URL"])


@pytest.fixture
def engine(session_engine: Engine) -> Iterator[Engine]:
    clear_source_tables(session_engine)
    yield session_engine
    clear_source_tables(session_engine)


@pytest.fixture
def client(engine: Engine) -> TestClient:
    return TestClient(create_app(build_api_router(*build_controllers(engine))))
