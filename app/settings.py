import os
from dotenv import load_dotenv

load_dotenv()

ISSUER = os.getenv("KEYCLOAK_ISSUER", "http://keycloak:8080/realms/auction")
JWKS_URL = os.getenv(
    "KEYCLOAK_JWKS_URL",
    f"{ISSUER}/protocol/openid-connect/certs"
)

KEYCLOAK_AUDIENCE = os.getenv("KEYCLOAK_AUDIENCE", "auction-client")
JWT_ALG = os.getenv("JWT_ALG", "RS256")
JWKS_TTL_SECONDS = int(os.getenv("JWKS_TTL_SECONDS", "300"))
