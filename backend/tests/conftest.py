import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import get_db
from app.main import app
from app.models import Base

base_url  = os.environ["DATABASE_URL"].rsplit("/", 1)[0]
engine = create_engine(f"{base_url}/{os.environ['POSTGRES_DB']}_test")
assert engine.url.database.endswith("_test") # Ici on vérifie que l'on se connecte bien à la base de données de test jamais à la base de données de production
TestingSession = sessionmaker(bind=engine)

@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

@pytest.fixture
def client():
    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.fixture
def db_session():
    db = TestingSession()
    yield db
    db.close()

@pytest.fixture
def make_user(client):
    def _make(email, password="password123"):
        client.post("/auth/register", json={"email": email, "password": password})
        response = client.post("/auth/login", json={"email": email, "password": password})
        return {"Authorization": f"Bearer {response.json()['access_token']}"}
    return _make
    