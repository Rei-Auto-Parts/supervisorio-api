from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock


def build_fake_engine(*results: list[dict[str, Any]] | object) -> MagicMock:
    """Engine falso: cada `execute` devolve o proximo resultado (linhas ou valor unico)."""
    engine = MagicMock()
    answers = []
    for result in results:
        answer = MagicMock()
        if isinstance(result, list):
            answer.mappings.return_value.all.return_value = result
            answer.mappings.return_value.one.return_value = result[0] if result else None
        else:
            answer.scalar_one.return_value = result
        answers.append(answer)
    engine.connect.return_value.__enter__.return_value.execute.side_effect = answers
    return engine


def last_params(engine: MagicMock) -> dict[str, Any]:
    execute = engine.connect.return_value.__enter__.return_value.execute
    return dict(execute.call_args.args[1])
