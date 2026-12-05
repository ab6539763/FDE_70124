"""JWT authentication & RBAC dependencies (`shopper_agent` | `ops_manager` | `admin`)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
from typing import Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt

from omni_app.core.config import get_settings


def _hash_pw(raw: str) -> str:
    return hashlib.sha256(f"omniretail-salt::{raw}".encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class RetailUser:
    username: str
    display_name: str
    role: str  # shopper_agent | ops_manager | admin
    department: str
    password_hash: str


DEMO_USERS: dict[str, RetailUser] = {
    "shopper_agent": RetailUser(
        username="shopper_agent",
        display_name="林小雨（智能导购与一线客服）",
        role="shopper_agent",
        department="全渠道消费者服务部",
        password_hash=_hash_pw("shopper123"),
    ),
    "ops_manager": RetailUser(
        username="ops_manager",
        display_name="周明哲（售后风控运营主管）",
        role="ops_manager",
        department="售后风控与HITL审批组",
        password_hash=_hash_pw("ops123"),
    ),
    "admin": RetailUser(
        username="admin",
        display_name="苏致远（FDE 平台系统管理员）",
        role="admin",
        department="零售AI架构与AIOps中心",
        password_hash=_hash_pw("admin123"),
    ),
}

bearer_scheme = HTTPBearer(auto_error=False)


def authenticate_user(username: str, password: str, demo_switch: bool = False) -> RetailUser:
    user = DEMO_USERS.get(username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号不存在")
    if not demo_switch and _hash_pw(password) != user.password_hash:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码校验失败")
    return user


def create_access_token(user: RetailUser) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.username,
        "name": user.display_name,
        "role": user.role,
        "dept": user.department,
        "tenant": settings.default_tenant,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.jwt_expire_minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> RetailUser:
    if not creds or not creds.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未提供有效 Bearer JWT")
    settings = get_settings()
    try:
        payload = jwt.decode(creds.credentials, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"JWT 验签失败: {exc}") from exc
    username = str(payload.get("sub", ""))
    user = DEMO_USERS.get(username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="JWT 关联账号无效")
    return user


def require_roles(*allowed_roles: str) -> Callable[[RetailUser], RetailUser]:
    def _dep(user: RetailUser = Depends(get_current_user)) -> RetailUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"RBAC 权限不足：当前角色 {user.role}，操作需要 {list(allowed_roles)}",
            )
        return user

    return _dep
