"""Shared pytest fixtures using an isolated MongoDB test database."""

import os
import pytest
from config import Config
from database.connection import reset_connection
from database.seed import seed_database


@pytest.fixture(scope="session", autouse=True)
def configure_test_db():
    """Point MongoDB to a dedicated test database so dev data is untouched."""
    Config.MONGO_URI = os.getenv("TEST_MONGO_URI", "mongodb://localhost:27017/smart_library_ai_test")
    Config.AI_PROVIDER = "rule_based"
    reset_connection()
    seed_database(reset=True)
    yield
    reset_connection()


@pytest.fixture()
def client():
    from app import create_app
    app = create_app(testing=True)
    with app.test_client() as c:
        yield c


@pytest.fixture()
def student_headers(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "alex.morgan@university.edu", "password": "Student@123"},
    )
    assert res.status_code == 200
    token = res.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def admin_headers(client):
    res = client.post(
        "/api/auth/login",
        json={"email": "admin@smartlibrary.edu", "password": "Admin@123"},
    )
    assert res.status_code == 200
    token = res.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
