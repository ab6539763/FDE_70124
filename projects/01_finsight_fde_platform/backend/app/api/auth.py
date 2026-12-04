"""Auth & RBAC endpoints for FinSight-FDE."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from app.core.security import DEMO_USERS, DemoUser, authenticate_user, create_access_token, get_current_user
from app.models.schemas import LoginRequest, LoginResponse, UserInfo


router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
def login(req: LoginRequest) -> LoginResponse:
    user = authenticate_user(req.username, req.password, demo_switch=req.demo_switch)
    token = create_access_token(user)
    return LoginResponse(
        access_token=token,
        user=UserInfo(
            username=user.username,
            display_name=user.display_name,
            role=user.role,
            department=user.department,
        ),
    )


@router.get("/me", response_model=UserInfo)
def me(user: DemoUser = Depends(get_current_user)) -> UserInfo:
    return UserInfo(
        username=user.username,
        display_name=user.display_name,
        role=user.role,
        department=user.department,
    )


@router.get("/demo-accounts")
def list_demo_accounts() -> list[dict[str, str]]:
    return [
        {
            "username": u.username,
            "display_name": u.display_name,
            "role": u.role,
            "department": u.department,
        }
        for u in DEMO_USERS.values()
    ]
