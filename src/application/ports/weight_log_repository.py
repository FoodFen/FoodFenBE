"""Persistence port for weight logs. Structural typing via Protocol."""

from __future__ import annotations

from datetime import date
from typing import Protocol
from uuid import UUID

from src.domain.entities.weight_log import WeightLog


class WeightLogRepositoryProtocol(Protocol):
    async def create(self, log: WeightLog) -> WeightLog: ...

    async def get_by_id(self, log_id: UUID) -> WeightLog | None: ...

    async def update(self, log: WeightLog) -> WeightLog:
        """Full replace. Raise ``WeightLogNotFoundException`` if it doesn't exist."""
        ...

    async def list_by_date_range(
        self, user_id: int, from_date: date, to_date: date
    ) -> list[WeightLog]:
        """Inclusive range, filtered on ``recorded_at``."""
        ...
