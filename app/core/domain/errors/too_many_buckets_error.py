from __future__ import annotations


class TooManyBucketsError(Exception):
    """A granularidade pedida gera pontos demais para o periodo."""

    def __init__(self, max_buckets: int) -> None:
        super().__init__(f"a granularidade gera mais de {max_buckets} pontos; escolha uma maior")
        self.max_buckets = max_buckets
