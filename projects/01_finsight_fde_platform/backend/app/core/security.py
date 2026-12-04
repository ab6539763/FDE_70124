"""JWT authentication and RBAC dependency controls for FinSight-FDE."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
from typing import Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt

from app.core.config import get_settings


def _hash_pw(raw: str) -> str:
    return hashlib.sha256(f"finsight-salt::{raw}".encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class DemoUser:
    username: str
    display_name: str
    role: str  # analyst | risk_officer | admin
    department: str
    password_hash: str


DEMO_USERS: dict[str, DemoUser] = {
    "analyst": DemoUser(
        username="analyst",
        display_name="张明远（资深投研分析师）",
        role="analyst",
        department="宏观与行业研究部",
        password_hash=_hash_pw("analyst123"),
    ),
    "risk_officer": DemoUser(
        username="risk_officer",
        display_name="陈静怡（高级合规风控官）",
        role="risk_officer",
        department="合规与风险控制部",
        password_hash=_hash_pw("risk123"),
    ),
    "admin": DemoUser(
        username="admin",
        display_name="王启航（FDE 系统管理员）",
        role="admin",
        department="金融科技与AIOps中心",
        password_hash=_hash_pw("admin123"),
    ),
}

bearer_scheme = HTTPBearer(auto_error=False)


def authenticate_user(username: str, password: str, demo_switch: bool = False) -> DemoUser:
    user = DEMO_USERS.get(username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号不存在")
    if not demo_switch and _hash_pw(password) != user.password_hash:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码校验失败")
    return user


def create_access_token(user: DemoUser) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.username,
        "name": user.display_name,
        "role": user.role,
        "dept": user.department,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.jwt_expire_minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> DemoUser:
    if creds is None or not creds.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="缺少 Bearer JWT 认证令牌",
        )
    settings = get_settings()
    try:
        payload = jwt.decode(
            creds.credentials, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"令牌无效或已过期: {exc}",
        ) from exc
    username = payload.get("sub", "")
    user = DEMO_USERS.get(username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效用户主体")
    return user


def require_roles(*allowed_roles: str) -> Callable[[DemoUser], DemoUser]:
    def _checker(user: DemoUser = Depends(get_current_user)) -> DemoUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"RBAC 权限拒绝：当前角色 [{user.role}] 无权执行此操作，需角色 {list(allowed_roles)}",
            )
        return user

    return _checker
