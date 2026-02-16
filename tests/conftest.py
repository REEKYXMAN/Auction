import os
import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session", autouse=True)
def _set_env():
    os.environ["KEYCLOAK_ISSUER"] = "http://keycloak:8080/realms/auction"
    os.environ["KEYCLOAK_JWKS_URL"] = "http://keycloak:8080/realms/auction/protocol/openid-connect/certs"
    os.environ["KEYCLOAK_AUDIENCE"] = "auction-client"
    os.environ["JWT_ALG"] = "RS256"
    os.environ["JWKS_TTL_SECONDS"] = "300"


@pytest.fixture()
def client():
    from app.main import app
    return TestClient(app)

