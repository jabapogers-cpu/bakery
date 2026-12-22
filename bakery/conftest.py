import pytest
from fastapi.testclient import TestClient

import db
from app import app


# клиент для тестов, у каждого теста своя чистая база
@pytest.fixture
def client(tmp_path):
    db.DB_PATH = str(tmp_path / "test.db")
    db.init_db()
    return TestClient(app)
