import os
import time
import requests
from dotenv import load_dotenv
from jose import jwt, JWTError
from fastapi import FastAPI, Depends, Header, HTTPException

load_dotenv()

KEYCLOAK_BASE_URL = os.getenv("KEYCLOAK_BASE_URL", "http://keycloak:8080")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "auction")
KEYCLOAK_AUDIENCE = os.getenv("KEYCLOAK_AUDIENCE", "account")

ISSUER = f"{KEYCLOAK_BASE_URL}/realms/{KEYCLOAK_REALM}"
JWKS_URL = f"{ISSUER}/protocol/openid-connect/certs"

app = FastAPI()

_jwks_cache = {"keys": None, "ts": 0}
JWKS_TTL_SECONDS = 300


def get_jwks():
    now = time.time()
    if _jwks_cache["keys"] and (now - _jwks_cache["ts"] < JWKS_TTL_SECONDS):
        return _jwks_cache["keys"]

    r = requests.get(JWKS_URL, timeout=5)
    r.raise_for_status()
    data = r.json()
    _jwks_cache["keys"] = data
    _jwks_cache["ts"] = now
    return data


def verify_token_and_get_claims(token: str) -> dict:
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
            algorithms=["RS256"],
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


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/me")
def me(user=Depends(get_current_user)):

    return {"username": user["username"], "email": user["email"], "roles": user["roles"]}


@app.get("/admin")
def admin_only(user=Depends(require_role("admin"))):
    return {"ok": True, "message": "admin access granted", "user": user["username"]}
