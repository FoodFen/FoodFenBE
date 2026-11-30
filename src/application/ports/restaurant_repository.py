"""Persistence port for restaurants and their dishes (one aggregate)."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from src.application.dtos.admin import AdminRestaurantRowDTO
from src.domain.entities.dish import Dish
from src.domain.entities.restaurant import Restaurant
from src.domain.enums import AdminRestaurantSort, ModerationStatus, SortOrder


class RestaurantRepositoryProtocol(Protocol):
    async def add(self, restaurant: Restaurant) -> None:
        """Raise ``RestaurantAlreadyExistsException`` if the owner already has one."""
        ...

    async def get_by_id(self, restaurant_id: UUID) -> Restaurant | None: ...

    async def get_by_owner(self, user_id: int) -> Restaurant | None: ...

    async def update(self, restaurant: Restaurant) -> None: ...

    async def list_for_admin(
        self,
        needs_review: bool,
        status: ModerationStatus | None,
        q: str | None,
        offset: int,
        limit: int,
        sort: AdminRestaurantSort,
        order: SortOrder,
    ) -> tuple[list[AdminRestaurantRowDTO], int]:
        """Ordered by ``sort`` in ``order`` (id breaks ties, in the same direction): the page
        ``[offset, offset + limit)`` and the total match count. ``needs_review``: pending restaurants, or approved ones with at least one pending
        dish. ``q``: substring of the restaurant name, owner name or owner email."""
        ...

    async def add_dish(self, dish: Dish) -> None: ...

    async def get_dish(self, dish_id: UUID) -> Dish | None: ...

    async def update_dish(self, dish: Dish) -> None: ...

    async def delete_dish(self, dish_id: UUID) -> None: ...

    async def list_dishes(self, restaurant_id: UUID) -> list[Dish]:
        """Every status, oldest first."""
        ...

    async def list_public_dishes(self) -> list[tuple[Dish, Restaurant]]:
        """Approved dishes of approved restaurants, with their restaurant. No particular order."""
        ...
