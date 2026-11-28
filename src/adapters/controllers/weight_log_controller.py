"""Weight log endpoints. HTTP <-> application DTO translation only."""

from __future__ import annotations

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from src.adapters.schemas.weight_log_schemas import (
    CreateWeightLogRequest,
    UpdateWeightLogRequest,
    WeightLogResponse,
)
from src.application.dtos.weight_log import CreateWeightLogInputDTO, UpdateWeightLogInputDTO
from src.infrastructure.di import (
    CreateWeightLogUseCaseDep,
    CurrentUserDep,
    ListWeightLogsUseCaseDep,
    UpdateWeightLogUseCaseDep,
)

router = APIRouter(prefix="/weight-logs", tags=["weight-logs"])


@router.post("", response_model=WeightLogResponse)
async def create_weight_log(
    body: CreateWeightLogRequest, user: CurrentUserDep, use_case: CreateWeightLogUseCaseDep
) -> WeightLogResponse:
    input_dto = CreateWeightLogInputDTO(
        user_id=user.id, weight=body.weight, client_id=body.client_id, recorded_at=body.recorded_at
    )
    result = await use_case.execute(input_dto)
    return WeightLogResponse.from_dto(result)


@router.get("", response_model=list[WeightLogResponse])
async def list_weight_logs(
    user: CurrentUserDep,
    use_case: ListWeightLogsUseCaseDep,
    from_: Annotated[date, Query(alias="from")],
    to: Annotated[date, Query()],
) -> list[WeightLogResponse]:
    result = await use_case.execute(user.id, from_, to)
    return [WeightLogResponse.from_dto(dto) for dto in result]


@router.patch("/{log_id}", response_model=WeightLogResponse)
async def update_weight_log(
    log_id: UUID,
    body: UpdateWeightLogRequest,
    user: CurrentUserDep,
    use_case: UpdateWeightLogUseCaseDep,
) -> WeightLogResponse:
    input_dto = UpdateWeightLogInputDTO(weight=body.weight, recorded_at=body.recorded_at)
    result = await use_case.execute(user_id=user.id, log_id=log_id, input_dto=input_dto)
    return WeightLogResponse.from_dto(result)
