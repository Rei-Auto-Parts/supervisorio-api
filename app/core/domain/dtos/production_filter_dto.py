from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProductionFilterDto:
    """Recorte pedido na tela. Lista vazia: moldadoras ativas e todos os misturadores."""

    machines: tuple[str, ...] = ()
    mixers: tuple[str, ...] = ()
