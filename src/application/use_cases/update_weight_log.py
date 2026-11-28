"""Use case: full-replace an existing weight log (same-day edit-in-place)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.application.dtos.weight_log import UpdateWeightLogInputDTO, WeightLogOutputDTO
from src.application.ports.weight_log_repository import WeightLogRepositoryProtocol
from src.domain.entities.weight_log import WeightLog
from src.domain.exceptions import WeightLogNotFoundException


@dataclass
class UpdateWeightLogUseCase:
    weight_logs: WeightLogRepositoryProtocol

    async def execute(
        self, user_id: int, log_id: UUID, input_dto: UpdateWeightLogInputDTO
    ) -> WeightLogOutputDTO:
        existing = await self.weight_logs.get_by_id(log_id)
        if existing is None or existing.user_id != user_id:
            raise WeightLogNotFoundException(f"no weight log {log_id}")

        log = WeightLog(
            id=log_id,
            user_id=user_id,
            weight=input_dto.weight,
            recorded_at=input_dto.recorded_at or existing.recorded_at,
            client_id=existing.client_id,
        )
        updated = await self.weight_logs.update(log)
        return WeightLogOutputDTO.from_entity(updated)
