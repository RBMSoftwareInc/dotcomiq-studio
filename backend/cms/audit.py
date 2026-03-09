"""
Publish audit: log who published what and when (CMSAuditLog).
"""
from datetime import datetime
from extensions import db
from db.cms_models import CMSAuditLog


def log_publish(entity_type: str, entity_id: int, user_id=None, project_id=None, display_name=None,
                live_version_before=None, live_version_after=None):
    """Append a publish audit entry; store live_version_before/after for rollback."""
    summary = f"Published {entity_type} #{entity_id}"
    if display_name:
        summary = f"Published {entity_type} {display_name}"
    meta = {}
    if project_id is not None:
        meta["project_id"] = project_id
    if live_version_before is not None:
        meta["live_version_before"] = live_version_before
    if live_version_after is not None:
        meta["live_version_after"] = live_version_after
    entry = CMSAuditLog(
        user_id=user_id,
        action="publish",
        entity_type=entity_type,
        entity_id=entity_id,
        summary=summary,
        meta_data=meta if meta else None,
        timestamp=datetime.utcnow(),
    )
    db.session.add(entry)
