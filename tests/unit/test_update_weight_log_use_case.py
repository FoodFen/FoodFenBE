"""UpdateWeightLogUseCase unit tests. No I/O."""

from __future__ import annotations

from datetime import date

import pytest

from src.application.dtos.weight_log import UpdateWeightLogInputDTO
from src.application.use_cases.update_weight_log import UpdateWeightLogUseCase
from src.domain.entities.weight_log import WeightLog
from src.domain.exceptions import WeightLogNotFoundException


class FakeWeightLogRepo:
    def __init__(self, *logs: WeightLog) -> None:
        self._by_id = {log.id: log for log in logs}

    async def get_by_id(self, log_id):
        return self._by_id.get(log_id)

    async def update(self, log: WeightLog) -> WeightLog:
        self._by_id[log.id] = log
        return log


def _log() -> WeightLog:
    return WeightLog.create(1, 60.4, date(2026, 1, 15), client_id="weight_1")


async def test_update_changes_weight_and_keeps_client_id_and_date():
    log = _log()
    use_case = UpdateWeightLogUseCase(weight_logs=FakeWeightLogRepo(log))

    result = await use_case.execute(
        user_id=1, log_id=log.id, input_dto=UpdateWeightLogInputDTO(weight=59.0)
    )

    assert result.weight == 59.0
    assert result.client_id == "weight_1"
    assert result.recorded_at == date(2026, 1, 15)


async def test_update_stores_an_explicit_recorded_at():
    log = _log()
    use_case = UpdateWeightLogUseCase(weight_logs=FakeWeightLogRepo(log))

    result = await use_case.execute(
        user_id=1,
        log_id=log.id,
        input_dto=UpdateWeightLogInputDTO(weight=59.0, recorded_at=date(2026, 1, 16)),
    )

    assert result.recorded_at == date(2026, 1, 16)


async def test_update_raises_not_found_for_another_users_log():
    log = _log()
    use_case = UpdateWeightLogUseCase(weight_logs=FakeWeightLogRepo(log))
    with pytest.raises(WeightLogNotFoundException):
        await use_case.execute(
            user_id=999, log_id=log.id, input_dto=UpdateWeightLogInputDTO(weight=59.0)
        )


async def test_update_raises_not_found_for_a_missing_log():
    use_case = UpdateWeightLogUseCase(weight_logs=FakeWeightLogRepo())
    with pytest.raises(WeightLogNotFoundException):
        await use_case.execute(
            user_id=1, log_id=_log().id, input_dto=UpdateWeightLogInputDTO(weight=59.0)
        )
