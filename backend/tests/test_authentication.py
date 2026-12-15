from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_db
from app.core.config import get_settings
from app.main import app
from app.models.revoked_token import RevokedToken
from app.models.user import User, UserRole
from app.services.security import create_access_token, hash_password, verify_password


class ScalarRows:
    def __init__(self, values):
        self.values = values

    def all(self):
        return self.values


class FakeSession:
    def __init__(self, users: list[User]):
        self.users = {user.id: user for user in users}
        self.revoked_tokens: dict[str, RevokedToken] = {}

    async def get(self, model, key):
        if model is User:
            return self.users.get(key)
        if model is RevokedToken:
            return self.revoked_tokens.get(key)
        return None

    async def scalar(self, statement):
        description = statement.column_descriptions[0]
        sql = str(statement)
        params = statement.compile().params
        if "count(" in sql.lower():
            return len(self.users)
        if "users.username" in sql:
            username = next(iter(params.values()))
            user = next((candidate for candidate in self.users.values() if candidate.username == username), None)
            return user if description["name"] == "User" else (user.id if user else None)
        return None

    async def scalars(self, _statement):
        return ScalarRows(list(self.users.values()))

    def add(self, item):
        if isinstance(item, User):
            if item.id is None:
                item.id = uuid4()
            self.users[item.id] = item
        elif isinstance(item, RevokedToken):
            self.revoked_tokens[item.jti] = item

    async def commit(self):
        return None

    async def refresh(self, _item):
        return None


def make_user(username="admin", role=UserRole.ADMIN, is_active=True, password="YaxshiParol123!"):
    return User(
        id=uuid4(),
        full_name="Test User",
        username=username,
        password_hash=hash_password(password),
        role=role,
        is_active=is_active,
    )


@pytest.fixture
def session():
    return FakeSession([])


@pytest.fixture
def client(session):
    async def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def auth_headers(user: User):
    return {"Authorization": f"Bearer {create_access_token(str(user.id))}"}


def test_successful_login(client, session):
    user = make_user()
    session.users[user.id] = user

    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "YaxshiParol123!"})

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["user"]["username"] == "admin"
    assert "password_hash" not in response.text


def test_login_rejects_unknown_username(client):
    response = client.post("/api/v1/auth/login", json={"username": "missing", "password": "YaxshiParol123!"})
    assert response.status_code == 401


def test_login_rejects_incorrect_password(client, session):
    user = make_user()
    session.users[user.id] = user
    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "noto'g'ri"})
    assert response.status_code == 401


def test_login_rejects_inactive_user(client, session):
    user = make_user(is_active=False)
    session.users[user.id] = user
    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "YaxshiParol123!"})
    assert response.status_code == 401


def test_current_user_endpoint(client, session):
    user = make_user()
    session.users[user.id] = user
    response = client.get("/api/v1/auth/me", headers=auth_headers(user))
    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)


def test_invalid_and_expired_jwt_are_rejected(client):
    invalid = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid"})
    assert invalid.status_code == 401

    settings = get_settings()
    expired = jwt.encode(
        {"sub": str(uuid4()), "jti": str(uuid4()), "iat": datetime.now(UTC), "exp": datetime.now(UTC) - timedelta(minutes=1)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_admin_only_endpoint_rejects_operator(client, session):
    operator = make_user(username="operator", role=UserRole.OPERATOR)
    session.users[operator.id] = operator
    response = client.get("/api/v1/users", headers=auth_headers(operator))
    assert response.status_code == 403


def test_admin_creates_operator_and_prevents_duplicate_username(client, session):
    admin = make_user()
    session.users[admin.id] = admin
    headers = auth_headers(admin)
    payload = {"full_name": "Yangi Xodim", "username": "operator", "password": "YaxshiParol123!", "role": "operator"}

    created = client.post("/api/v1/users", json=payload, headers=headers)
    duplicate = client.post("/api/v1/users", json=payload, headers=headers)

    assert created.status_code == 201
    assert created.json()["role"] == "operator"
    assert "password_hash" not in created.text
    assert duplicate.status_code == 409


def test_inactive_user_cannot_access_protected_endpoint(client, session):
    user = make_user(is_active=False)
    session.users[user.id] = user
    assert client.get("/api/v1/auth/me", headers=auth_headers(user)).status_code == 401


def test_logout_revokes_token(client, session):
    user = make_user()
    session.users[user.id] = user
    headers = auth_headers(user)
    logout = client.post("/api/v1/auth/logout", headers=headers)
    rejected = client.get("/api/v1/auth/me", headers=headers)
    assert logout.status_code == 204
    assert rejected.status_code == 401


def test_password_hashing_and_verification():
    password_hash = hash_password("YaxshiParol123!")
    assert password_hash != "YaxshiParol123!"
    assert verify_password("YaxshiParol123!", password_hash)
    assert not verify_password("noto'g'ri", password_hash)
