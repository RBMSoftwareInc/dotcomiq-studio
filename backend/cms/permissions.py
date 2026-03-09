"""
CMS permission and lock checks for project/publish lifecycle.
Uses X-User-Id and X-User-Role headers when ENFORCE_CMS_AUTH is true.
Role matrix: viewer < editor < publisher < approver < admin.
"""
from flask import request, jsonify
from extensions import db
from db.cms_models import CMSLock

# Role -> set of permissions (view, create, edit, delete, lock, publish, approve, admin)
ROLE_PERMISSIONS = {
    "viewer": {"view"},
    "content_author": {"view", "create", "edit", "delete", "lock"},  # own only in full RBAC
    "editor": {"view", "create", "edit", "delete", "lock"},
    "publisher": {"view", "create", "edit", "delete", "lock", "publish"},
    "approver": {"view", "create", "edit", "delete", "lock", "publish", "approve"},
    "admin": {"view", "create", "edit", "delete", "lock", "publish", "approve", "admin"},
}


def get_current_user_from_request():
    """
    Resolve current user from request (dev: X-User-Id, X-User-Role headers).
    Returns (user_id: int or None, role: str or None).
    """
    user_id = request.headers.get("X-User-Id")
    role = (request.headers.get("X-User-Role") or "").strip().lower() or None
    if user_id is not None:
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            user_id = None
    if role and role not in ROLE_PERMISSIONS:
        role = "viewer"  # fallback
    return (user_id, role)


def has_permission(permission: str, role: str) -> bool:
    """Check if role has the given permission. Admin has all."""
    if not role:
        return False
    perms = ROLE_PERMISSIONS.get(role, set())
    return "admin" in perms or permission in perms


def require_permission(permission: str):
    """
    If ENFORCE_CMS_AUTH: require current user to have permission; else allow.
    Returns (None, None) if allowed, or (response, status_code) to return.
    """
    from flask import current_app
    if not current_app.config.get("ENFORCE_CMS_AUTH"):
        return (None, None)
    user_id, role = get_current_user_from_request()
    if user_id is None or role is None:
        return (jsonify({"error": "Authentication required (X-User-Id, X-User-Role)"}), 401)
    if not has_permission(permission, role):
        return (jsonify({"error": f"Permission denied: {permission} required"}), 403)
    return (None, None)


def is_entity_locked(entity_type: str, entity_id: int):
    """
    Check if catalog entity is locked (active CMSLock).
    Returns (is_locked: bool, locked_by_user_id: int or None).
    """
    lock = db.session.query(CMSLock).filter_by(
        entity_type=entity_type,
        entity_id=entity_id,
        status="active",
    ).first()
    if lock and lock.locked_by is not None:
        return (True, lock.locked_by)
    return (False, None)


def require_can_edit_entity(entity_type: str, entity_id: int):
    """
    If ENFORCE_CMS_AUTH: require current user to hold lock (or be admin) to edit/delete.
    Returns (None, None) if allowed, or (response, status_code) to return.
    """
    from flask import current_app
    if not current_app.config.get("ENFORCE_CMS_AUTH"):
        return (None, None)
    user_id, role = get_current_user_from_request()
    if user_id is None or role is None:
        return (jsonify({"error": "Authentication required (X-User-Id, X-User-Role)"}), 401)
    if has_permission("admin", role):
        return (None, None)
    locked, locked_by = is_entity_locked(entity_type, entity_id)
    if not locked:
        if has_permission("edit", role):
            return (None, None)
        return (jsonify({"error": "Permission denied: edit required"}), 403)
    if locked_by == user_id:
        return (None, None)
    return (jsonify({"error": "Entity is locked by another user; only locker or admin can edit"}), 403)


def require_can_publish():
    """If ENFORCE_CMS_AUTH: require publish permission. Returns (None, None) or (response, status_code)."""
    return require_permission("publish")


def require_can_approve():
    """If ENFORCE_CMS_AUTH: require approve permission. Returns (None, None) or (response, status_code)."""
    return require_permission("approve")
