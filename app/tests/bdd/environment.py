import os

from fastapi.testclient import TestClient

from infra.api.api_router import build_api_router
from infra.api.api_server import create_app
from infra.init.controllers_init import build_controllers
from tests.support.source_tables_fixture import build_test_engine, clear_source_tables


def before_all(context):
    context.engine = build_test_engine(os.environ["DATABASE_URL"])
    context.client = TestClient(create_app(build_api_router(*build_controllers(context.engine))))


def before_scenario(context, scenario):
    clear_source_tables(context.engine)


def after_all(context):
    clear_source_tables(context.engine)
