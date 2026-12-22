from __future__ import annotations

from typing import Literal

Granularity = Literal["day", "week", "month", "year"]

# Ate quantos dias cada nivel continua legivel com rotulo em todos os pontos.
MAX_DAYS_BY_DAY = 45
MAX_DAYS_BY_WEEK = 190
MAX_DAYS_BY_MONTH = 366 * 4

# Teto de pontos no eixo quando a granularidade e escolhida na mao.
MAX_BUCKETS = 400
