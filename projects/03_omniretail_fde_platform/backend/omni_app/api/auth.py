"""Authentication & Demo RBAC Role Switch endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from omni_app.core.config import get_settings
from omni_app.core.security import (
    DEMO_USERS,
    RetailUser,
    authenticate_user,
    create_access_token,
    get_current_user,
)
from omni_app.models.schemas import LoginRequest, TokenResponse


router = APIRouter(prefix="/api/v1/retail/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest) -> TokenResponse:
    user = authenticate_user(req.username, req.password, demo_switch=req.demo_switch)
    token = create_access_token(user)
    return TokenResponse(
        access_token=token,
        username=user.username,
        display_name=user.display_name,
        role=user.role,
        department=user.department,
        tenant_id=get_settings().default_tenant,
    )


@router.get("/me")
def me(user: RetailUser = Depends(get_current_user)) -> dict[str, str]:
    return {
        "username": user.username,
        "display_name": user.display_name,
        "role": user.role,
        "department": user.department,
        "tenant_id": get_settings().default_tenant,
    }


@router.get("/demo-users")
def list_demo_users() -> list[dict[str, str]]:
    return [
        {
            "username": u.username,
            "display_name": u.display_name,
            "role": u.role,
            "department": u.department,
        }
        for u in DEMO_USERS.values()
    ]
