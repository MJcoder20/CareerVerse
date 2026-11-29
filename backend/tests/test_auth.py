
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.core.dependencies import get_supabase_auth_user
from app.models.user import User


@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(
        bind=engine,
        tables=[User.__table__],
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    db = TestingSessionLocal()

    yield db

    db.close()
    Base.metadata.drop_all(
        bind=engine,
        tables=[User.__table__],
    )
    engine.dispose()


@pytest.fixture
def client(test_db):
    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def set_supabase_user(auth_user):
    app.dependency_overrides[get_supabase_auth_user] = (
        lambda: auth_user
    )


def make_supabase_user(
    uid="11111111-1111-4111-8111-111111111111",
    email="test@example.com",
    verified=True,
):
    return {
        "id": uid,
        "email": email,
        "email_confirmed_at": (
            "2026-01-01T00:00:00Z" if verified else None
        ),
        "user_metadata": {
            "full_name": "Test User"
        },
    }


def test_sync_profile_creates_new_user(client, test_db):
    auth_user = make_supabase_user()
    set_supabase_user(auth_user)

    response = client.post("/api/v1/auth/sync-profile")

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert data["is_verified"] is True
    assert data["is_active"] is True

    user = test_db.query(User).filter(
        User.supabase_uid == auth_user["id"]
    ).first()

    assert user is not None
    assert user.hashed_password is None
    assert user.total_xp == 0


def test_sync_profile_rejects_unverified_email(client, test_db):
    auth_user = make_supabase_user(verified=False)
    set_supabase_user(auth_user)

    response = client.post("/api/v1/auth/sync-profile")

    assert response.status_code == 403
    assert response.json()["detail"] == "Please verify your email first"

    assert test_db.query(User).count() == 0


def test_sync_profile_links_existing_account(client, test_db):
    user = User(
        email="test@example.com",
        full_name="Existing User",
        is_active=True,
        is_verified=False,
    )

    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    auth_user = make_supabase_user()
    set_supabase_user(auth_user)

    response = client.post("/api/v1/auth/sync-profile")

    assert response.status_code == 200
    assert response.json()["id"] == user.id
    assert response.json()["is_verified"] is True

    test_db.refresh(user)

    assert user.supabase_uid == auth_user["id"]
    assert user.is_verified is True


def test_sync_profile_rejects_already_linked_identity(client, test_db):
    user = User(
        supabase_uid="22222222-2222-4222-8222-222222222222",
        email="test@example.com",
        full_name="Existing User",
        is_active=True,
        is_verified=True,
    )

    test_db.add(user)
    test_db.commit()

    auth_user = make_supabase_user()
    set_supabase_user(auth_user)

    response = client.post("/api/v1/auth/sync-profile")

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This account is already linked to another identity"
    )


def test_sync_profile_rejects_inactive_user(client, test_db):
    auth_user = make_supabase_user()

    user = User(
        supabase_uid=auth_user["id"],
        email=auth_user["email"],
        full_name="Inactive User",
        is_active=False,
        is_verified=True,
    )

    test_db.add(user)
    test_db.commit()

    set_supabase_user(auth_user)

    response = client.post("/api/v1/auth/sync-profile")

    assert response.status_code == 403
    assert response.json()["detail"] == "Your account is inactive"


def test_get_profile_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_get_profile_with_supabase_identity(client, test_db):
    auth_user = make_supabase_user()

    user = User(
        supabase_uid=auth_user["id"],
        email=auth_user["email"],
        full_name="Test User",
        is_active=True,
        is_verified=True,
    )

    test_db.add(user)
    test_db.commit()

    set_supabase_user(auth_user)

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["email"] == user.email
    assert response.json()["is_verified"] is True


def test_get_profile_rejects_unknown_supabase_user(client):
    auth_user = make_supabase_user()
    set_supabase_user(auth_user)

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "User not found or inactive"
