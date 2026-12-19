from unittest.mock import Mock

import pytest
from sqlmodel import select

from ..core.config import settings
from ..models.link import Link
from ..cache_service import link
from ..services import rate_limiter_serivice

LONG_URL = "https://example.com/articles/123?view=full"


@pytest.fixture(autouse=True)
def redis_mock(monkeypatch):
    cache = Mock()
    cache.get.return_value = None
    cache.incr.return_value = 1
    monkeypatch.setattr(link, "r", cache)
    monkeypatch.setattr(rate_limiter_serivice, "r", cache)
    return cache


@pytest.fixture
def created_link(authenticated_test_client):
    response = authenticated_test_client.post("/link/shortern", json={"long_url": LONG_URL})
    assert response.status_code == 201
    return response.json()


def test_short_link_creation_success(created_link, test_session):
    code = created_link["short_code"]
    assert len(code) == 6 and code.isalnum()
    assert created_link["long_url"] == LONG_URL
    row = test_session.get(Link, created_link["id"])
    assert row.short_code == code
    assert row.long_url == LONG_URL
    assert row.created_by == 1


@pytest.mark.parametrize("origin", ["http://localhost:8000", "https://short.example.com/"])
def test_my_links_redirect_url(authenticated_test_client, created_link, monkeypatch, origin):
    monkeypatch.setattr(settings, "base_url", origin)
    response = authenticated_test_client.get("/link/my_links")
    assert response.status_code == 200
    code = created_link["short_code"]
    assert response.json()[0]["short_url"] == f"{origin.rstrip('/')}/link/{code}"


def test_missing_long_url(authenticated_test_client):
    response = authenticated_test_client.post("/link/shortern", json={})
    assert response.status_code == 422


def test_create_requires_login(test_client):
    response = test_client.post("/link/shortern", json={"long_url": LONG_URL})
    assert response.status_code == 401


def test_delete_requires_login(test_client):
    assert test_client.delete("/link/abc123").status_code == 401


def test_delete_link(authenticated_test_client, created_link, test_session, redis_mock):
    code = created_link["short_code"]
    response = authenticated_test_client.delete(f"/link/{code}")

    assert response.status_code == 204
    assert response.content == b""
    assert test_session.get(Link, created_link["id"]) is None
    redis_mock.delete.assert_called_once_with(f"url:{code}")


def test_delete_missing_link(authenticated_test_client, redis_mock):
    response = authenticated_test_client.delete("/link/missing")
    assert response.status_code == 404
    redis_mock.delete.assert_not_called()


def test_cannot_delete_another_users_link(authenticated_test_client, test_session, redis_mock):
    row = Link(long_url=LONG_URL, short_code="abc123", created_by=2)
    test_session.add(row)
    test_session.commit()

    response = authenticated_test_client.delete("/link/abc123")

    assert response.status_code == 403
    assert test_session.exec(select(Link).where(Link.short_code == "abc123")).one() == row
    redis_mock.delete.assert_not_called()


def test_redirect_populates_cache(test_client, created_link, redis_mock):
    code = created_link["short_code"]
    response = test_client.get(f"/link/{code}", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"] == LONG_URL
    redis_mock.set.assert_called_once_with(f"url:{code}", LONG_URL, ex=3600)


def test_redirect_from_cache(test_client, redis_mock):
    redis_mock.get.return_value = LONG_URL
    response = test_client.get("/link/abc123", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"] == LONG_URL
    redis_mock.get.assert_called_once_with("url:abc123")
    redis_mock.set.assert_not_called()


def test_redirect_missing_link(test_client, redis_mock):
    response = test_client.get("/link/missing", follow_redirects=False)
    assert response.status_code == 404
    redis_mock.set.assert_not_called()


def test_redirect_rate_limit(test_client, redis_mock):
    redis_mock.incr.side_effect = [10, 11]
    redis_mock.get.return_value = LONG_URL
    assert test_client.get("/link/abc123", follow_redirects=False).status_code == 302
    assert test_client.get("/link/abc123", follow_redirects=False).status_code == 429
    redis_mock.get.assert_called_once()
