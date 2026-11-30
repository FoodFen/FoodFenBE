"""Persistence port for the AI's unmatched food names."""

from __future__ import annotations

from collections.abc import Collection, Sequence
from datetime import datetime
from typing import Protocol
from uuid import UUID

from src.domain.entities.food_miss import FoodMiss
from src.domain.enums import FoodMissSort, FoodMissStatus, SortOrder


class FoodMissRepositoryProtocol(Protocol):
    async def record(self, misses: Sequence[tuple[str, str]], language: str, at: datetime) -> None:
        """Upsert ``(key, display name)`` pairs (distinct keys) in one statement, isolated from the caller's
        transaction. A known key gets ``count + 1`` and ``last_seen_at``; its name, language and status are kept."""
        ...

    async def list(
        self,
        status: FoodMissStatus,
        offset: int,
        limit: int,
        q: str | None = None,
        sort: FoodMissSort = FoodMissSort.COUNT,
        order: SortOrder = SortOrder.DESC,
    ) -> tuple[list[FoodMiss], int]:
        """One page plus the total of that status (and ``q``: accent- and case-insensitive substring of the name
        or key). ``count`` sorts ``count`` then ``last_seen_at``, ``lastSeen`` the latter alone, ``name`` the
        lowercased name; ``id`` always breaks ties."""
        ...

    async def get(self, miss_id: UUID) -> FoodMiss | None: ...

    async def update(self, miss: FoodMiss) -> None:
        """Write ``status`` and ``resolved_food_id``."""
        ...

    async def resolve_open(self, keys: Collection[str], food_id: UUID) -> None:
        """Mark every ``open`` miss whose key is in ``keys`` as resolved by ``food_id``."""
        ...
