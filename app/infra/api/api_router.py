from __future__ import annotations

from typing import Protocol

from fastapi import APIRouter


class HasRouter(Protocol):
    router: APIRouter


def build_api_router(*controllers: HasRouter) -> APIRouter:
    """Todas as rotas da API moram sob `/api`."""
    router = APIRouter(prefix="/api")
    for controller in controllers:
        router.include_router(controller.router)
    return router
