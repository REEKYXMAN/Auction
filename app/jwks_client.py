import time
import requests
from fastapi import HTTPException

from .settings import JWKS_URL, JWKS_TTL_SECONDS

# простой кеш JWKS, чтобы не дёргать Keycloak на каждый запрос
_jwks_cache = {"keys": None, "ts": 0}


def get_jwks() -> dict:
    now = time.time()
    if _jwks_cache["keys"] and (now - _jwks_cache["ts"] < JWKS_TTL_SECONDS):
        return _jwks_cache["keys"]

    try:
        r = requests.get(JWKS_URL, timeout=5)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"JWKS fetch failed: {str(e)}")

    _jwks_cache["keys"] = data
    _jwks_cache["ts"] = now
    return data