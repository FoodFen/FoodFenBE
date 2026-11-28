"""GetStreakUseCase — unit tests against an in-memory fake repository."""

from __future__ import annotations

from datetime import date
from uuid import uuid4

from src.application.use_cases.get_streak import GetStreakUseCase
from src.domain.entities.streak import Streak


class FakeStreakRepository:
    def __init__(self, *streaks: Streak) -> None:
        self._by_user = {s.user_id: s for s in streaks}

    async def get_by_user(self, user_id: int) -> Streak | None:
        return self._by_user.get(user_id)


async def test_returns_none_when_the_user_has_no_row():
    assert await GetStreakUseCase(streaks=FakeStreakRepository()).execute(1) is None


async def test_returns_the_users_row():
    streak = Streak(
        id=uuid4(),
        user_id=1,
        current_streak=3,
        longest_streak=5,
        last_active_date=date(2026, 1, 15),
    )

    result = await GetStreakUseCase(streaks=FakeStreakRepository(streak)).execute(1)

    assert result is not None
    assert (result.id, result.current_streak, result.longest_streak) == (streak.id, 3, 5)
