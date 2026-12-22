from __future__ import annotations


class ComponentNotFoundError(Exception):
    """O componente pedido nao existe em `app.component`."""

    def __init__(self, component: str) -> None:
        super().__init__(f"componente desconhecido: {component}")
        self.component = component
