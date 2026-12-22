from __future__ import annotations


class InvalidPeriodError(Exception):
    """O fim do periodo vem antes do inicio."""

    def __init__(self) -> None:
        super().__init__("o fim do periodo deve ser igual ou posterior ao inicio")
