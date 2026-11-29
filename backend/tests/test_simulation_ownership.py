import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.core.dependencies import get_supabase_auth_user
from app.models.user import User
from app.models.simulation import SimulationSession


@pytest.fixture
def ownership_setup():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    tables = [
        User.__table__,
        SimulationSession.__table__,
    ]

    Base.metadata.create_all(bind=engine, tables=tables)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    db = TestingSessionLocal()

    user_a = User(
        supabase_uid="11111111-1111-4111-8111-111111111111",
        email="usera@example.com",
        full_name="User A",
        is_active=True,
        is_verified=True,
    )

    user_b = User(
        supabase_uid="22222222-2222-4222-8222-222222222222",
        email="userb@example.com",
        full_name="User B",
        is_active=True,
        is_verified=True,
    )

    db.add_all([user_a, user_b])
    db.commit()
    db.refresh(user_a)
    db.refresh(user_b)

    foreign_session = SimulationSession(
        user_id=user_b.id,
        career_slug="software-engineer",
        scenario_id="nexatech-login-outage",
        status="in_progress",
        current_step=1,
        score=0,
        state={},
    )

    db.add(foreign_session)
    db.commit()
    db.refresh(foreign_session)

    def override_get_db():
        yield db

    def override_supabase_auth():
        return {
            "id": user_a.supabase_uid,
            "email": user_a.email,
            "email_confirmed_at": "2026-01-01T00:00:00Z",
        }

    app.dependency_overrides[get_supabase_auth_user] = (
        override_supabase_auth
    )

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield {
            "client": client,
            "user_a": user_a,
            "user_b": user_b,
            "foreign_session": foreign_session,
        }

    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine, tables=tables)
    engine.dispose()


def test_user_cannot_retrieve_another_users_simulation(ownership_setup):
    client = ownership_setup["client"]
    user_a = ownership_setup["user_a"]
    foreign_session = ownership_setup["foreign_session"]


    response = client.get(
        f"/api/v1/simulations/{foreign_session.id}",
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Simulation session not found."


def test_user_cannot_submit_decision_to_another_users_simulation(
    ownership_setup,
):
    client = ownership_setup["client"]
    user_a = ownership_setup["user_a"]
    foreign_session = ownership_setup["foreign_session"]


    response = client.post(
        f"/api/v1/simulations/{foreign_session.id}/decisions",
        json={"option_id": "any-option"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Simulation session not found."


def test_user_cannot_access_another_users_assessment(ownership_setup):
    client = ownership_setup["client"]
    user_a = ownership_setup["user_a"]
    foreign_session = ownership_setup["foreign_session"]


    response = client.get(
        f"/api/v1/simulations/{foreign_session.id}/assessment",
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Simulation session not found."
