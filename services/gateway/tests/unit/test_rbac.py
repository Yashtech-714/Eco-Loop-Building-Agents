"""Unit tests for RBAC Role Hierarchy."""

from src.auth.rbac import ROLE_HIERARCHY, UserRole


def test_role_hierarchy_permissions():
    """Verify Admin role inherits Operator and Viewer permissions."""
    admin_allowed = ROLE_HIERARCHY[UserRole.ADMIN]
    assert UserRole.ADMIN in admin_allowed
    assert UserRole.OPERATOR in admin_allowed
    assert UserRole.VIEWER in admin_allowed

    op_allowed = ROLE_HIERARCHY[UserRole.OPERATOR]
    assert UserRole.OPERATOR in op_allowed
    assert UserRole.ADMIN not in op_allowed
