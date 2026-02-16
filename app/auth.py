import os
from jose import jwt, JWTError
from fastapi import Depends, Header, HTTPException

from .jwks_client import get_jwks
from .settings import ISSUER, KEYCLOAK_AUDIENCE, JWT_ALG


# ВКЛЮЧАЕТ mock-режим проверки токена (для нагрузочного тестирования без Keycloak/криптографии)
# По умолчанию выключено.
AUTH_MOCK = os.getenv("AUTH_MOCK", "0") == "1"


def verify_token_and_get_claims(token: str) -> dict:
    # MOCK режим: никакой криптографии, всегда "валидный" пользователь
    if AUTH_MOCK:
        return {
            "preferred_username": "load_user",
            "email": "load_user@example.com",
            "realm_access": {"roles": ["admin", "buyer", "seller"]},
        }

    try:
        unverified_header = jwt.get_unverified_header(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token header")

    kid = unverified_header.get("kid")
    if not kid:
        raise HTTPException(status_code=401, detail="Token missing kid")

    jwks = get_jwks()
    key = None
    for k in jwks.get("keys", []):
        if k.get("kid") == kid:
            key = k
            break

    if not key:
        raise HTTPException(status_code=401, detail="Unknown signing key (kid)")

    try:
        claims = jwt.decode(
            token,
            key,
            algorithms=[JWT_ALG],
            audience=KEYCLOAK_AUDIENCE,
            issuer=ISSUER,
            options={"verify_aud": True, "verify_iss": True},
        )
        return claims
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Token verification failed: {str(e)}")


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    token = authorization.split(" ", 1)[1].strip()
    claims = verify_token_and_get_claims(token)

    username = claims.get("preferred_username")
    email = claims.get("email")
    roles = (claims.get("realm_access") or {}).get("roles", [])

    return {"username": username, "email": email, "roles": roles, "claims": claims}


def require_role(role: str):
    def _dep(user=Depends(get_current_user)):
        if role not in user["roles"]:
            raise HTTPException(status_code=403, detail=f"Missing role: {role}")
        return user

    return _dep
