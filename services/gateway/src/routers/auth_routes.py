"""
Authentication REST Routes

Endpoints for user authentication: login, token refresh, logout, and user profile inspection.
"""

from pydantic import BaseModel, Field

from fastapi import APIRouter, Depends, Request

from shared.contracts.responses import SuccessResponse
from shared.exceptions import UnauthorizedError
from src.auth.jwt import JWTAuthManager
from src.auth.rbac import AuthenticatedUser, UserRole, get_current_user

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])


class LoginRequest(BaseModel):
    """User login request payload."""

    username: str = Field(..., example="admin")
    password: str = Field(..., example="admin123")


class TokenResponse(BaseModel):
    """JWT Token response payload."""

    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in_seconds: int = 3600
    user_role: str


@router.post("/login", response_model=SuccessResponse[TokenResponse])
async def login(
    payload: LoginRequest,
    request: Request,
) -> SuccessResponse[TokenResponse]:
    """Authenticate user and issue JWT access and refresh tokens."""
    auth_manager: JWTAuthManager = request.app.state.auth_manager

    # Simulated authentication logic (admin/admin123, operator/op123, viewer/view123)
    if payload.username == "admin" and payload.password == "admin123":
        role = UserRole.ADMIN
    elif payload.username == "operator" and payload.password == "op123":
        role = UserRole.OPERATOR
    elif payload.username == "viewer" and payload.password == "view123":
        role = UserRole.VIEWER
    else:
        raise UnauthorizedError("Invalid username or password.")

    access_token = auth_manager.create_access_token(subject=payload.username, role=role.value)
    refresh_token = auth_manager.create_refresh_token(subject=payload.username)

    token_data = TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user_role=role.value,
    )
    return SuccessResponse(data=token_data, message="Login successful.")


@router.get("/me", response_model=SuccessResponse[dict])
async def get_current_user_profile(
    user: AuthenticatedUser = Depends(get_current_user),
) -> SuccessResponse[dict]:
    """Inspect current authenticated user profile and roles."""
    return SuccessResponse(data={"username": user.username, "role": user.role.value})
