from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_db
from app.api.routes.citizens import citizen_statement
from app.main import app
from app.models.activity_log import ActivityLog
from app.models.citizen import Citizen
from app.models.region import Region
from app.models.revoked_token import RevokedToken
from app.models.user import User, UserRole
from app.schemas.citizen import CitizenQuery
from app.services.security import create_access_token, hash_password


class Rows:
    def __init__(self, values):
        self.values = values

    def all(self):
        return self.values


class CitizenSession:
    def __init__(self):
        self.users: dict = {}
        self.citizens: dict = {}
        self.regions: dict = {}
        self.revoked_tokens: dict = {}
        self.activity_logs: list[ActivityLog] = []

    async def get(self, model, key):
        collections = {
            User: self.users,
            Citizen: self.citizens,
            Region: self.regions,
            RevokedToken: self.revoked_tokens,
        }
        return collections.get(model, {}).get(key)

    async def scalar(self, statement):
        sql = str(statement).lower()
        if "count(" in sql and "citizens" in sql:
            return len(self.citizens)
        return None

    async def scalars(self, statement):
        sql = str(statement).lower()
        if "from regions" in sql:
            return Rows(sorted(self.regions.values(), key=lambda region: region.name))
        return Rows(list(self.citizens.values()))

    def add(self, item):
        if isinstance(item, Citizen):
            if item.id is None:
                item.id = uuid4()
            self.citizens[item.id] = item
        elif isinstance(item, ActivityLog):
            self.activity_logs.append(item)

    async def flush(self):
        return None

    async def commit(self):
        return None

    async def refresh(self, _item):
        return None


def make_user(role=UserRole.OPERATOR):
    return User(
        id=uuid4(),
        full_name="Xodim",
        username=f"user-{uuid4()}",
        password_hash=hash_password("YaxshiParol123!"),
        role=role,
        is_active=True,
    )


def headers(user):
    return {"Authorization": f"Bearer {create_access_token(str(user.id))}"}


@pytest.fixture
def session():
    return CitizenSession()


@pytest.fixture
def client(session):
    async def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def add_region(session, *, parent_id=None, active=True):
    region = Region(
        id=uuid4(),
        name="Toshkent",
        parent_id=parent_id,
        is_active=active,
        created_at=datetime.now(UTC),
    )
    session.regions[region.id] = region
    return region


def add_citizen(session, *, region_id=None, active=True, name="Ali Valiyev"):
    citizen = Citizen(
        id=uuid4(),
        full_name=name,
        external_id=None,
        phone_number="+998901234567",
        address="Manzil",
        region_id=region_id,
        debt_amount=Decimal("120.50"),
        is_active=active,
    )
    session.citizens[citizen.id] = citizen
    return citizen


def test_operator_creates_citizen_and_activity_log(client, session):
    operator = make_user()
    session.users[operator.id] = operator
    region = add_region(session)
    payload = {
        "full_name": "  Ali Valiyev  ",
        "phone_number": "90 123-45-67",
        "region_id": str(region.id),
        "debt_amount": "125.50",
    }

    response = client.post("/api/v1/citizens", json=payload, headers=headers(operator))

    assert response.status_code == 201
    assert response.json()["phone_number"] == "+998901234567"
    assert response.json()["debt_amount"] == "125.50"
    assert session.activity_logs[0].action == "citizen.created"
    assert session.activity_logs[0].user_id == operator.id


def test_citizen_retrieval_and_update_with_debt_log(client, session):
    admin = make_user(UserRole.ADMIN)
    session.users[admin.id] = admin
    citizen = add_citizen(session)

    fetched = client.get(f"/api/v1/citizens/{citizen.id}", headers=headers(admin))
    updated = client.patch(
        f"/api/v1/citizens/{citizen.id}",
        json={"debt_amount": "10.00", "address": "Yangi manzil"},
        headers=headers(admin),
    )

    assert fetched.status_code == 200
    assert updated.status_code == 200
    assert updated.json()["debt_amount"] == "10.00"
    assert session.activity_logs[-1].details["debt_amount"] == {"from": "120.50", "to": "10.00"}


def test_invalid_citizen_input_and_negative_debt_are_rejected(client, session):
    operator = make_user()
    session.users[operator.id] = operator

    invalid_name = client.post("/api/v1/citizens", json={"full_name": "   "}, headers=headers(operator))
    invalid_phone = client.post(
        "/api/v1/citizens", json={"full_name": "Ali", "phone_number": "123"}, headers=headers(operator)
    )
    negative_debt = client.post(
        "/api/v1/citizens", json={"full_name": "Ali", "debt_amount": "-0.01"}, headers=headers(operator)
    )

    assert invalid_name.status_code == 422
    assert invalid_phone.status_code == 422
    assert negative_debt.status_code == 422


def test_invalid_region_reference_is_rejected(client, session):
    operator = make_user()
    session.users[operator.id] = operator
    response = client.post(
        "/api/v1/citizens",
        json={"full_name": "Ali", "region_id": str(uuid4())},
        headers=headers(operator),
    )
    assert response.status_code == 422


def test_status_change_is_available_to_operator_and_logged(client, session):
    operator = make_user()
    session.users[operator.id] = operator
    citizen = add_citizen(session)
    response = client.patch(
        f"/api/v1/citizens/{citizen.id}/status", json={"is_active": False}, headers=headers(operator)
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False
    assert session.activity_logs[-1].action == "citizen.status_changed"


def test_search_filtering_and_pagination_query_builder():
    region_id = uuid4()
    district_id = uuid4()
    statement, count_statement = citizen_statement(
        CitizenQuery(
            search="Ali",
            region_id=region_id,
            district_id=district_id,
            is_active=True,
            page=2,
            page_size=10,
            sort_by="debt_amount",
            sort_order="asc",
        )
    )
    sql = str(statement).lower()
    assert "like" in sql
    assert "region_id" in sql
    assert "limit" in sql and "offset" in sql
    assert "count" in str(count_statement).lower()


def test_operator_and_administrator_can_list_citizens(client, session):
    operator = make_user(UserRole.OPERATOR)
    admin = make_user(UserRole.ADMIN)
    session.users.update({operator.id: operator, admin.id: admin})
    add_citizen(session)

    operator_response = client.get("/api/v1/citizens?page=1&page_size=20", headers=headers(operator))
    admin_response = client.get("/api/v1/citizens?page=1&page_size=20", headers=headers(admin))

    assert operator_response.status_code == 200
    assert admin_response.status_code == 200
    assert operator_response.json()["total"] == 1


def test_regions_are_available_to_authenticated_operator(client, session):
    operator = make_user()
    session.users[operator.id] = operator
    region = add_region(session)
    listed = client.get("/api/v1/regions", headers=headers(operator))
    fetched = client.get(f"/api/v1/regions/{region.id}", headers=headers(operator))
    assert listed.status_code == 200
    assert fetched.status_code == 200
