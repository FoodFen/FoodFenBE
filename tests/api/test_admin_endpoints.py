"""Admin guard, moderation and dashboard. End-to-end against the real app + SQLite."""

from __future__ import annotations

from src.domain.enums import UserRole


async def test_me_carries_role_and_null_restaurant(client, make_user):
    headers, _ = await make_user("plain@example.com")
    me = (await client.get("/auth/me", headers=headers)).json()
    assert me["role"] == "user"
    assert me["restaurantId"] is None


async def test_sign_in_session_carries_role(client, make_user):
    await make_user("boss@example.com", admin=True)
    resp = await client.post("/auth/sign-in", json={"email": "boss@example.com", "password": "s3cret-pass"})
    assert resp.json()["user"]["role"] == "admin"


async def test_non_admin_is_forbidden(client, make_user):
    headers, _ = await make_user("plain@example.com")
    resp = await client.get("/admin/restaurants", headers=headers)
    assert resp.status_code == 403
    assert "message" in resp.json()


async def test_admin_routes_need_a_token(client):
    assert (await client.get("/admin/restaurants")).status_code == 401


async def test_demoted_admin_is_forbidden_immediately(client, make_user, set_role):
    headers, user_id = await make_user("boss@example.com", admin=True)
    first = await client.get("/admin/restaurants", headers=headers)
    assert first.status_code == 200 and first.json()["restaurants"] == []
    await set_role(user_id, UserRole.USER)
    assert (await client.get("/admin/restaurants", headers=headers)).status_code == 403


async def _restaurant_with(client, make_user, restaurant_body, dish_body, email, name, dishes=0):
    headers, _ = await make_user(email)
    r = (await client.post("/restaurants", json={**restaurant_body, "name": name}, headers=headers)).json()
    ids = []
    for _ in range(dishes):
        ids.append((await client.post("/restaurants/mine/dishes", json=dish_body, headers=headers)).json()["id"])
    return headers, r["id"], ids


async def _review(client, admin, kind, id_, decision, reason=None):
    body = {"decision": decision} | ({"reason": reason} if reason else {})
    return await client.post(f"/admin/{kind}/{id_}/review", json=body, headers=admin)


async def test_queue_includes_approved_restaurant_with_pending_dish(
    client, make_user, restaurant_body, dish_body
):
    admin, _ = await make_user("admin@example.com", admin=True)
    _, a, _ = await _restaurant_with(client, make_user, restaurant_body, dish_body, "a@x.co", "A pending")
    _, b, b_dishes = await _restaurant_with(client, make_user, restaurant_body, dish_body, "b@x.co", "B done", 1)
    _, c, c_dishes = await _restaurant_with(client, make_user, restaurant_body, dish_body, "c@x.co", "C new dish", 2)
    _, d, _ = await _restaurant_with(client, make_user, restaurant_body, dish_body, "d@x.co", "D rejected", 1)
    for rid in (b, c):
        await _review(client, admin, "restaurants", rid, "approved")
    await _review(client, admin, "dishes", b_dishes[0], "approved")
    await _review(client, admin, "dishes", c_dishes[0], "approved")
    await _review(client, admin, "restaurants", d, "rejected", "fake")

    queue = (await client.get("/admin/restaurants?needsReview=true", headers=admin)).json()
    assert queue["total"] == 2
    by_name = {row["name"]: row for row in queue["restaurants"]}
    assert set(by_name) == {"A pending", "C new dish"}
    assert (by_name["C new dish"]["dishCount"], by_name["C new dish"]["pendingDishCount"]) == (2, 1)
    assert by_name["A pending"]["ownerEmail"] == "a@x.co"

    everything = (await client.get("/admin/restaurants", headers=admin)).json()
    assert everything["total"] == 4 and len(everything["restaurants"]) == 4
    rejected = (await client.get("/admin/restaurants?status=rejected", headers=admin)).json()
    assert [(r["name"], r["rejectionReason"]) for r in rejected["restaurants"]] == [("D rejected", "fake")]


async def test_restaurant_list_search_and_paging(client, make_user, restaurant_body, dish_body):
    admin, _ = await make_user("admin@example.com", admin=True)
    for i, name in enumerate(["Pho 24", "Bun Cha 100%", "Com Tam", "Pho Hanoi", "Banh Mi"]):
        await _restaurant_with(client, make_user, restaurant_body, dish_body, f"owner{i}@x.co", name)

    def get(query):
        return client.get(f"/admin/restaurants?{query}", headers=admin)

    page1 = (await get("limit=2")).json()
    assert page1["total"] == 5 and page1["nextCursor"] == "2"
    page2 = (await get("limit=2&cursor=2")).json()
    page3 = (await get("limit=2&cursor=4")).json()
    assert page3["nextCursor"] is None
    names = [r["name"] for page in (page1, page2, page3) for r in page["restaurants"]]
    assert sorted(names) == ["Banh Mi", "Bun Cha 100%", "Com Tam", "Pho 24", "Pho Hanoi"]

    by_name = (await get("q=pho")).json()  # case-insensitive
    assert by_name["total"] == 2 and {r["name"] for r in by_name["restaurants"]} == {"Pho 24", "Pho Hanoi"}
    by_email = (await get("q=OWNER3@")).json()
    assert [r["name"] for r in by_email["restaurants"]] == ["Pho Hanoi"]
    assert (await get("q=100%25")).json()["total"] == 1  # '%' is literal
    assert (await get("q=%25")).json()["total"] == 1
    assert (await get("q=nothing")).json() == {"restaurants": [], "total": 0, "nextCursor": None}
    # q combines with status and pages by the filtered total
    assert (await get("q=pho&status=approved")).json()["total"] == 0
    filtered = (await get("q=pho&limit=1")).json()
    assert filtered["total"] == 2 and filtered["nextCursor"] == "1"


async def test_restaurant_list_search_matches_owner_name(client, make_user, restaurant_body, dish_body):
    admin, _ = await make_user("admin@example.com", admin=True)
    signup = await client.post(
        "/auth/sign-up", json={"email": "zed@x.co", "password": "s3cret-pass", "displayName": "Nguyen Van Zed"}
    )
    headers = {"Authorization": f"Bearer {signup.json()['accessToken']}"}
    await client.post("/restaurants", json=restaurant_body, headers=headers)
    rows = (await client.get("/admin/restaurants?q=van zed", headers=admin)).json()["restaurants"]
    assert [r["ownerEmail"] for r in rows] == ["zed@x.co"]


async def test_restaurant_list_search_ignores_accents(client, make_user, restaurant_body):
    admin, _ = await make_user("admin@example.com", admin=True)
    for email, owner, name in (
        ("a@x.co", "Nguyễn Văn Ân", "Bún Chả Hương Liên"),
        ("b@x.co", "Lê Bình", "Quán Đậu Phụ"),
    ):
        signup = await client.post(
            "/auth/sign-up", json={"email": email, "password": "s3cret-pass", "displayName": owner}
        )
        headers = {"Authorization": f"Bearer {signup.json()['accessToken']}"}
        await client.post("/restaurants", json={**restaurant_body, "name": name}, headers=headers)

    async def names(q):
        rows = (await client.get(f"/admin/restaurants?q={q}", headers=admin)).json()["restaurants"]
        return [r["name"] for r in rows]

    assert await names("bun cha") == ["Bún Chả Hương Liên"]
    assert await names("dau") == ["Quán Đậu Phụ"]
    assert await names("ĐẬU") == ["Quán Đậu Phụ"]
    assert await names("nguyen van an") == ["Bún Chả Hương Liên"]
    assert await names("Bún Chả") == ["Bún Chả Hương Liên"]


async def test_restaurant_list_sort_and_order(client, make_user, restaurant_body, dish_body):
    admin, _ = await make_user("admin@example.com", admin=True)
    made = {}
    for i, (name, dishes) in enumerate([("apple", 0), ("Banana", 2), ("cherry", 1), ("date", 0)]):
        made[name] = (await _restaurant_with(client, make_user, restaurant_body, dish_body, f"o{i}@x.co", name, dishes))[1]

    async def get(query=""):
        resp = await client.get(f"/admin/restaurants?{query}", headers=admin)
        assert resp.status_code == 200, resp.text
        return [r["name"] for r in resp.json()["restaurants"]]

    created = ["apple", "Banana", "cherry", "date"]
    assert await get() == created  # default: updatedAt asc
    assert await get("sort=updatedAt&order=asc") == created
    assert await get("sort=updatedAt&order=desc") == created[::-1]
    assert await get("sort=name") == ["apple", "Banana", "cherry", "date"]  # case-insensitive
    assert await get("sort=name&order=desc") == ["date", "cherry", "Banana", "apple"]
    zero_by_id = sorted(["apple", "date"], key=made.get)
    assert await get("sort=pendingDishes") == [*zero_by_id, "cherry", "Banana"]  # ties: id, same direction
    assert await get("sort=pendingDishes&order=desc") == ["Banana", "cherry", *zero_by_id[::-1]]
    assert await get("sort=name&limit=2&cursor=2") == ["cherry", "date"]  # paging follows the sort


async def test_restaurant_list_rejects_bad_paging(client, make_user):
    admin, _ = await make_user("admin@example.com", admin=True)
    for query in ("limit=0", "limit=51", "cursor=abc", "sort=bogus", "order=up"):
        assert (await client.get(f"/admin/restaurants?{query}", headers=admin)).status_code == 422


async def test_detail_includes_full_menu(client, make_user, restaurant_body, dish_body):
    admin, _ = await make_user("admin@example.com", admin=True)
    _, rid, dish_ids = await _restaurant_with(client, make_user, restaurant_body, dish_body, "o@x.co", "R", 2)
    detail = (await client.get(f"/admin/restaurants/{rid}", headers=admin)).json()
    assert detail["restaurant"]["id"] == rid
    assert (detail["ownerName"], detail["ownerEmail"]) == ("U", "o@x.co")
    assert [d["id"] for d in detail["dishes"]] == dish_ids
    assert detail["dishes"][0]["kcal"] == 450


async def test_unknown_restaurant_is_404(client, make_user):
    admin, _ = await make_user("admin@example.com", admin=True)
    missing = "00000000-0000-0000-0000-000000000000"
    assert (await client.get(f"/admin/restaurants/{missing}", headers=admin)).status_code == 404
    assert (await _review(client, admin, "dishes", missing, "approved")).status_code == 404


async def test_reject_requires_reason_field_error(client, make_user, restaurant_body, dish_body):
    admin, _ = await make_user("admin@example.com", admin=True)
    _, rid, _ = await _restaurant_with(client, make_user, restaurant_body, dish_body, "o@x.co", "R")
    resp = await _review(client, admin, "restaurants", rid, "rejected")
    assert resp.status_code == 422 and "reason" in resp.json()["errors"]


async def test_repeat_review_is_idempotent_and_takedown_works(client, make_user, restaurant_body, dish_body):
    admin, _ = await make_user("admin@example.com", admin=True)
    _, rid, _ = await _restaurant_with(client, make_user, restaurant_body, dish_body, "o@x.co", "R")
    first = await _review(client, admin, "restaurants", rid, "approved")
    again = await _review(client, admin, "restaurants", rid, "approved")
    assert first.status_code == again.status_code == 200
    assert again.json()["status"] == "approved"
    down = await _review(client, admin, "restaurants", rid, "rejected", "food safety report")
    assert (down.json()["status"], down.json()["rejectionReason"]) == ("rejected", "food safety report")


async def test_dashboard_sums_only_paid_payments(client, make_user, restaurant_body):
    from datetime import UTC, datetime, timedelta, timezone
    from decimal import Decimal
    from uuid import uuid4

    from src.domain.enums import PaymentStatus, PlanType
    from src.infrastructure.db.models.payment_model import PaymentORM
    from src.infrastructure.db.session import SessionLocal

    admin, admin_id = await make_user("admin@example.com", admin=True)
    owner, _ = await make_user("owner@example.com")
    await client.post("/restaurants", json=restaurant_body, headers=owner)
    now = datetime.now(UTC)
    async with SessionLocal() as session:
        session.add_all([
            PaymentORM(id=uuid4(), user_id=admin_id, plan_type=PlanType.MONTHLY, amount=Decimal("99000"),
                       status=PaymentStatus.PAID, created_at=now, paid_at=now),
            PaymentORM(id=uuid4(), user_id=admin_id, plan_type=PlanType.ANNUAL, amount=Decimal("990000"),
                       status=PaymentStatus.PENDING, created_at=now, paid_at=None),
        ])
        await session.commit()

    today = datetime.now(timezone(timedelta(hours=7))).date().isoformat()
    resp = await client.get(f"/admin/dashboard?from={today}&to={today}", headers=admin)
    assert resp.status_code == 200
    body = resp.json()
    assert body["totals"] == {
        "premiumRevenue": 99000, "adRevenue": 0, "newUsers": 2, "newRestaurants": 1,
        "foodEntries": 0, "premiumUsers": 0,
    }
    assert body["daily"] == [{
        "date": today, "premiumRevenue": 99000, "adRevenue": 0, "newUsers": 2, "newRestaurants": 1,
        "foodEntries": 0,
    }]
    assert (body["from"], body["to"]) == (today, today)


async def test_dashboard_bad_range_is_400(client, make_user):
    admin, _ = await make_user("admin@example.com", admin=True)
    resp = await client.get("/admin/dashboard?from=2026-10-09&to=2026-10-08", headers=admin)
    assert resp.status_code == 400


async def test_review_emails_owner_only_when_status_changes(
    client, make_user, restaurant_body, dish_body, notifier
):
    admin, _ = await make_user("admin@example.com", admin=True)
    _, rid, dishes = await _restaurant_with(client, make_user, restaurant_body, dish_body, "o@x.co", "R", 2)

    await _review(client, admin, "restaurants", rid, "approved")
    await _review(client, admin, "restaurants", rid, "approved")  # same status: silent
    await _review(client, admin, "dishes", dishes[0], "approved")  # approvals are silent
    await _review(client, admin, "dishes", dishes[1], "rejected", "kcal is wrong")
    await _review(client, admin, "dishes", dishes[1], "rejected", "kcal is wrong")  # same status: silent
    await _review(client, admin, "restaurants", rid, "rejected", "food safety report")

    assert notifier.reviews == [
        {"email": "o@x.co", "restaurant": "R", "approved": True, "reason": None, "dish": None},
        {"email": "o@x.co", "restaurant": "R", "approved": False, "reason": "kcal is wrong", "dish": "Phở bò"},
        {"email": "o@x.co", "restaurant": "R", "approved": False, "reason": "food safety report", "dish": None},
    ]


async def test_review_message_links_to_owner_portal_and_includes_reason():
    from src.infrastructure.notifications.email_verification_notifier import _review_message

    subject, body, html = _review_message("Ann", "Quán Ngon", False, "bad photo", "Phở", "http://x/restaurant")
    assert "Phở" in subject and "Quán Ngon" in subject
    assert "Reason: bad photo" in body and "http://x/restaurant" in body
    assert "Lý do: bad photo" in body
    assert "http://x/restaurant" in html and "bad photo" in html
    subject, body, _ = _review_message(None, "Quán Ngon", True, None, None, "http://x/restaurant")
    assert "approved" in subject and "visible to diners" in body and "Hi there" in body


async def test_review_message_html_escapes_user_supplied_values():
    from src.infrastructure.notifications.email_verification_notifier import _review_message

    _, _, html = _review_message(
        "<i>Ann</i>", "<script>x</script>", False, "a<b", "Phở & co", "http://x/restaurant"
    )
    assert "<script>" not in html and "<i>" not in html and "a<b" not in html
    assert "&lt;script&gt;" in html and "Phở &amp; co" in html
