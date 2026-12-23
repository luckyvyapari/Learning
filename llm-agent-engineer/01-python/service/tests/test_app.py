import pytest
from fastapi.testclient import TestClient

from pagecheck.app import app

client = TestClient(app)
AUTH = {"Authorization": "Bearer test-token"}


@pytest.fixture(autouse=True)
def token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("API_TOKEN", "test-token")


def test_valid_request() -> None:
    response = client.post("/check", json={"url": "https://example.com"}, headers=AUTH)
    assert response.status_code == 200


def test_bad_url_is_rejected() -> None:
    response = client.post("/check", json={"url": "file:///x"}, headers=AUTH)
    assert response.status_code == 422


def test_wrong_token() -> None:
    response = client.post("/check", json={"url": "https://example.com"})
    assert response.status_code == 401
