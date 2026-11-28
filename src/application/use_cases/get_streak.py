"""Use case: read the caller's streak row (GET /streak). ``None`` when never pushed."""

from __future__ import annotations

from dataclasses import dataclass

from src.application.dtos.streak import StreakOutputDTO
from src.application.ports.streak_repository import StreakRepositoryProtocol


@dataclass
class GetStreakUseCase:
    streaks: StreakRepositoryProtocol

    async def execute(self, user_id: int) -> StreakOutputDTO | None:
        streak = await self.streaks.get_by_user(user_id)
        return StreakOutputDTO.from_entity(streak) if streak else None
