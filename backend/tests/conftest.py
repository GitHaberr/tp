import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db
from models import User, Task, TaskHistory, Notification
from security import hash_password

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(bind=engine, autoflush=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    boss = User(full_name="Иванов Иван", email="boss@firma.ru",
                password_hash=hash_password("1234"), role="boss")
    db.add(boss)
    db.commit()
    db.refresh(boss)

    db.add_all([
        User(full_name="Петров Алексей", email="petrov@firma.ru",
             password_hash=hash_password("1234"), role="employee", manager_id=boss.id),
        User(full_name="Сидорова Мария", email="sidorova@firma.ru",
             password_hash=hash_password("1234"), role="employee", manager_id=boss.id),
    ])
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def clean_db():
    db = TestingSessionLocal()
    db.query(Notification).delete()
    db.query(TaskHistory).delete()
    db.query(Task).delete()
    db.commit()
    db.close()


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def boss_token(client):
    r = client.post("/auth/login", json={"email": "boss@firma.ru", "password": "1234"})
    return r.json()["access_token"]


@pytest.fixture
def petrov_token(client):
    r = client.post("/auth/login", json={"email": "petrov@firma.ru", "password": "1234"})
    return r.json()["access_token"]


@pytest.fixture
def sidorova_token(client):
    r = client.post("/auth/login", json={"email": "sidorova@firma.ru", "password": "1234"})
    return r.json()["access_token"]


@pytest.fixture
def task_by_boss(client, boss_token):
    r = client.post(
        "/tasks",
        json={
            "title": "Тестовое поручение",
            "description": "Описание",
            "assignee_id": 2,
            "deadline": "2026-12-01"
        },
        headers={"Authorization": f"Bearer {boss_token}"}
    )
    assert r.status_code == 200
    return r.json()