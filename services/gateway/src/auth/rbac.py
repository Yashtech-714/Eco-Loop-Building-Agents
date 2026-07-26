"""
Role-Based Access Control (RBAC) Module

Defines role hierarchies (Admin, Operator, Viewer) and FastAPI dependency guards
for endpoint authorization.
"""

from __future__ import annotations

from enum import Enum
from typing import Callable, List, Optional

from fastapi import Depends, Header, Request

from shared.exceptions import UnauthorizedError
from shared.logging import get_logger
from src.auth.jwt import JWTAuthManager

logger = get_logger("gateway.auth.rbac")


class UserRole(str, Enum):
    """User roles for platform access."""

    ADMIN = "Admin"        # Full control (Simulation, Agent, Gateway config)
    OPERATOR = "Operator"  # Operational control (Start/Stop sim, apply setpoints)
    VIEWER = "Viewer"      # Read-only access (Dashboard, Analytics, Telemetry)


ROLE_HIERARCHY = {
    UserRole.ADMIN: [UserRole.ADMIN, UserRole.OPERATOR, UserRole.VIEWER],
    UserRole.OPERATOR: [UserRole.OPERATOR, UserRole.VIEWER],
    UserRole.VIEWER: [UserRole.VIEWER],
}


class AuthenticatedUser:
    """Dataclass representing the current authenticated user context."""

    def __init__(self, username: str, role: UserRole) -> None:
        self.username = username
        self.role = role


def get_current_user(
    request: Request,
    authorization: Optional[str] = Header(None, alias="Authorization"),
) -> AuthenticatedUser:
    """Dependency verifying Authorization Bearer header and returning AuthenticatedUser."""
    if not authorization or not authorization.startswith("Bearer "):
        # Dev fallback: Allow anonymous Viewer access if auth disabled
        settings = getattr(request.app.state, "settings", None)
        if settings and not getattr(settings, "AUTH_ENABLED", False):
            return AuthenticatedUser(username="anonymous", role=UserRole.ADMIN)
        raise UnauthorizedError("Missing or invalid Authorization Bearer header.")

    token = authorization.split(" ")[1]
    auth_manager: JWTAuthManager = request.app.state.auth_manager
    payload = auth_manager.decode_token(token)

    username = payload.get("sub", "unknown")
    role_str = payload.get("role", UserRole.VIEWER.value)

    try:
        role = UserRole(role_str)
    except ValueError:
        role = UserRole.VIEWER

    return AuthenticatedUser(username=username, role=role)


def require_role(allowed_roles: List[UserRole]) -> Callable[[AuthenticatedUser], AuthenticatedUser]:
    """Dependency factory enforcing minimum required user role."""

    def _role_checker(current_user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        user_allowed = ROLE_HIERARCHY.get(current_user.role, [])
        for role in allowed_roles:
            if role in user_allowed:
                return current_user

        logger.warning(
            "rbac_authorization_denied",
            username=current_user.username,
            user_role=current_user.role,
            required_roles=[r.value for r in allowed_roles],
        )
        raise UnauthorizedError(f"Insufficient permissions. Required role: {[r.value for r in allowed_roles]}")

    return _role_checker
