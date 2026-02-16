import pytest

def test_health_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_me_without_token_401(client):
    r = client.get("/me")
    assert r.status_code == 401


def test_me_with_valid_token_200(client, monkeypatch):
    from app import auth

    def fake_verify(_token: str) -> dict:
        return {
            "preferred_username": "test_user",
            "email": "test_user@example.com",
            "realm_access": {"roles": ["buyer"]},
        }

    monkeypatch.setattr(auth, "verify_token_and_get_claims", fake_verify)

    r = client.get("/me", headers={"Authorization": "Bearer fake.jwt.token"})
    assert r.status_code == 200

    data = r.json()
    assert data["username"] == "test_user"
    assert data["email"] == "test_user@example.com"
    assert "buyer" in data["roles"]


def test_admin_without_role_403(client, monkeypatch):
    from app import auth

    def fake_verify(_token: str) -> dict:
        return {
            "preferred_username": "test_user",
            "email": "test_user@example.com",
            "realm_access": {"roles": ["buyer"]},
        }

    monkeypatch.setattr(auth, "verify_token_and_get_claims", fake_verify)

    r = client.get("/admin", headers={"Authorization": "Bearer fake.jwt.token"})
    assert r.status_code == 403


def test_admin_with_admin_role_200(client, monkeypatch):
    from app import auth

    def fake_verify(_token: str) -> dict:
        return {
            "preferred_username": "test_user",
            "email": "test_user@example.com",
            "realm_access": {"roles": ["admin"]},
        }

    monkeypatch.setattr(auth, "verify_token_and_get_claims", fake_verify)

    r = client.get("/admin", headers={"Authorization": "Bearer fake.jwt.token"})
    assert r.status_code == 200

    data = r.json()
    assert data["ok"] is True
    assert data["user"] == "test_user"
