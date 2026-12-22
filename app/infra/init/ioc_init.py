from infra.api.api_entry import ApiEntry
from infra.api.api_router import build_api_router
from infra.api.api_server import create_app
from infra.init.controllers_init import build_controllers
from infra.init.migration_init import run_migrations
from infra.tools.config_tool import Settings
from infra.tools.database_tool import build_engine
from infra.tools.logger_tool import configure_logging


def build_api_entry() -> ApiEntry:
    """Monta a aplicacao com as implementacoes concretas. Fora da conta de cobertura."""
    settings = Settings()  # type: ignore[call-arg]
    configure_logging(settings.log_level)
    database_url = settings.database_url.get_secret_value()
    app = create_app(build_api_router(*build_controllers(build_engine(database_url))))

    def before_start() -> None:
        if settings.run_migrations_on_start:
            run_migrations(database_url)

    return ApiEntry(app, "0.0.0.0", settings.port, before_start)
