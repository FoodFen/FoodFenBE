"""GET /weight-logs — end-to-end against the real app."""

from __future__ import annotations

from datetime import date

from sqlalchemy.ext.asyncio import async_sessionmaker

from src.domain.entities.weight_log import WeightLog
from src.infrastructure.db.models.weight_log_model import WeightLogORM
from src.infrastructure.db.session import engine


async def test_returns_empty_list_in_a_given_range(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    resp = await client.get(
        "/weight-logs", params={"from": "2026-01-01", "to": "2026-01-31"}, headers=headers
    )
    assert resp.status_code == 200
    assert resp.json() == []


async def test_requires_auth(client):
    resp = await client.get("/weight-logs", params={"from": "2026-01-01", "to": "2026-01-31"})
    assert resp.status_code == 401


async def test_returns_the_seeded_log_with_camel_case_shape(client, signed_up):
    user_id = signed_up["user"]["id"]
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as session:
        session.add(
            WeightLogORM.from_domain(
                WeightLog.create(user_id, 60.4, date(2026, 1, 15), client_id="weight_1")
            )
        )
        await session.commit()

    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    resp = await client.get(
        "/weight-logs", params={"from": "2026-01-01", "to": "2026-01-31"}, headers=headers
    )

    assert resp.status_code == 200
    body = resp.json()
    assert len(body) == 1
    log = body[0]
    assert set(log.keys()) == {"id", "userId", "weight", "recordedAt", "clientId"}
    assert log["clientId"] == "weight_1"
    assert log["userId"] == user_id
    assert log["weight"] == 60.4
    assert log["recordedAt"] == "2026-01-15"


_CREATE_BODY = {"weight": 60.4, "clientId": "weight_1", "recordedAt": "2026-01-15"}


async def test_post_creates_a_log(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    resp = await client.post("/weight-logs", json=_CREATE_BODY, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["weight"] == 60.4


async def test_post_with_repeated_client_id_returns_the_same_log(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    first = (await client.post("/weight-logs", json=_CREATE_BODY, headers=headers)).json()
    second = (await client.post("/weight-logs", json=_CREATE_BODY, headers=headers)).json()
    assert first["id"] == second["id"]


async def test_post_echoes_client_id(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    resp = await client.post("/weight-logs", json=_CREATE_BODY, headers=headers)
    assert resp.json()["clientId"] == "weight_1"


async def test_patch_changes_the_weight_and_a_following_get_shows_it(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    created = (await client.post("/weight-logs", json=_CREATE_BODY, headers=headers)).json()

    resp = await client.patch(
        f"/weight-logs/{created['id']}", json={"weight": 59.0}, headers=headers
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["weight"] == 59.0
    assert body["clientId"] == "weight_1"
    assert body["recordedAt"] == "2026-01-15"  # omitted recordedAt keeps the existing one
    listed = await client.get(
        "/weight-logs", params={"from": "2026-01-01", "to": "2026-01-31"}, headers=headers
    )
    assert [row["weight"] for row in listed.json()] == [59.0]


async def test_patch_can_move_recorded_at(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    created = (await client.post("/weight-logs", json=_CREATE_BODY, headers=headers)).json()
    resp = await client.patch(
        f"/weight-logs/{created['id']}",
        json={"weight": 59.0, "recordedAt": "2026-01-16"},
        headers=headers,
    )
    assert resp.json()["recordedAt"] == "2026-01-16"


async def test_patch_rejects_another_users_log(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    created = (await client.post("/weight-logs", json=_CREATE_BODY, headers=headers)).json()
    other = await client.post(
        "/auth/sign-up",
        json={"email": "weightother@example.com", "password": "s3cret-pass", "displayName": "Other"},
    )
    other_headers = {"Authorization": f"Bearer {other.json()['accessToken']}"}

    resp = await client.patch(
        f"/weight-logs/{created['id']}", json={"weight": 59.0}, headers=other_headers
    )
    assert resp.status_code == 404


async def test_patch_unknown_id_returns_404(client, signed_up):
    headers = {"Authorization": f"Bearer {signed_up['accessToken']}"}
    resp = await client.patch(
        "/weight-logs/00000000-0000-0000-0000-000000000000", json={"weight": 59.0}, headers=headers
    )
    assert resp.status_code == 404
