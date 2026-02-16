from fastapi import FastAPI, Depends

from .auth import get_current_user, require_role

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/me")
def me(user=Depends(get_current_user)):
    return {"username": user["username"], "email": user["email"], "roles": user["roles"]}


@app.get("/admin")
def admin_only(user=Depends(require_role("admin"))):
    return {"ok": True, "message": "admin access granted", "user": user["username"]}
