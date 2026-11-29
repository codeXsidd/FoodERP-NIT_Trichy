"""Role-based authorization and current user dependencies."""

from typing import List
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Validate bearer token and return the authenticated user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception

    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account",
        )

    # Owner is a read-only oversight role. Enforce this server-side so direct
    # API calls cannot bypass the restricted frontend navigation.
    if user.role == UserRole.OWNER:
        owner_allowed_paths = {
            "/api/v1/auth/me",
            "/api/v1/dashboard/metrics",
            "/api/v1/dashboard/charts",
            "/api/v1/reports/gst-summary",
            "/api/v1/reports/sales/csv",
            "/api/v1/reports/purchases/csv",
            "/api/v1/reports/stock-summary/csv",
            "/api/v1/reports/inventory/csv",
            "/api/v1/reports/production-variance/csv",
            "/api/v1/reports/collections/csv",
            "/api/v1/reports/outstanding/csv",
            "/api/v1/reports/audit-summary/pdf",
            "/api/v1/audit",
        }
        if request.url.path not in owner_allowed_paths:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Owner access is read-only and limited to dashboard, reports and audit.",
            )

    return user


class RoleChecker:
    """Dependency for role-based endpoint authorization."""

    def __init__(self, allowed_roles: List[UserRole]):
        self.allowed_roles = allowed_roles

    def __call__(self, user: User = Depends(get_current_user)) -> User:
        if user.role == UserRole.ADMIN:
            return user  # ADMIN has superuser privileges across all modules
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: requires one of {[r.value for r in self.allowed_roles]}",
            )
        return user


# Role shortcuts
require_admin = RoleChecker([UserRole.ADMIN])
require_owner = RoleChecker([UserRole.ADMIN, UserRole.OWNER])
require_audit_reader = RoleChecker([UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.OWNER])
require_auditor_or_owner = require_audit_reader
require_salesman = RoleChecker([UserRole.ADMIN, UserRole.SALESMAN])
require_storekeeper = RoleChecker([UserRole.ADMIN, UserRole.STOREKEEPER])
require_production = RoleChecker([UserRole.ADMIN, UserRole.PRODUCTION_MANAGER])
require_accountant = RoleChecker([UserRole.ADMIN, UserRole.ACCOUNTANT])
require_store_or_prod = RoleChecker([UserRole.ADMIN, UserRole.STOREKEEPER, UserRole.PRODUCTION_MANAGER])
require_sales_or_accountant = RoleChecker([UserRole.ADMIN, UserRole.SALESMAN, UserRole.ACCOUNTANT])
