"""
CMS Project lifecycle APIs: projects, assets, lock/unlock, publish.
All routes are under prefix /api/v1/cms/projects.
"""
from flask import Blueprint, request, jsonify
from sqlalchemy import or_
from extensions import db
from db.cms_models import CMSProject, CMSProjectAsset, CMSProjectLog, CMSLock, CMSProjectMember, CMSUser
from db.cms_catalog_models import CMSCatalog, CMSCategory, CMSProduct, CMSSku
from datetime import datetime
from cms.permissions import require_can_publish, require_can_approve, get_current_user_from_request
from cms.audit import log_publish

cms_project_bp = Blueprint("cms_project_api", __name__)

# Project status workflow: draft → in_review → approved → published
PROJECT_STATUS_DRAFT = "draft"
PROJECT_STATUS_IN_REVIEW = "in_review"
PROJECT_STATUS_APPROVED = "approved"
PROJECT_STATUS_PUBLISHED = "published"

# Valid catalog entity types for project assets and locks
ENTITY_TYPES = ('catalog', 'category', 'product', 'sku')


def _resolve_display_name(entity_type: str, entity_id: int):
    """Resolve display name for a catalog entity by type and id."""
    if entity_type == 'catalog':
        c = db.session.query(CMSCatalog).filter_by(id=entity_id, is_head=True).first()
        return c.name if c else f"Catalog #{entity_id}"
    if entity_type == 'category':
        c = db.session.query(CMSCategory).filter_by(id=entity_id, is_head=True).first()
        return c.name if c else f"Category #{entity_id}"
    if entity_type == 'product':
        p = db.session.query(CMSProduct).filter_by(id=entity_id, is_head=True).first()
        return p.name if p else f"Product #{entity_id}"
    if entity_type == 'sku':
        s = db.session.query(CMSSku).filter_by(id=entity_id).first()
        return (s.sku_code if s else f"SKU #{entity_id}")
    return f"{entity_type}#{entity_id}"


def _entity_exists(entity_type: str, entity_id: int) -> bool:
    """Check that the catalog entity exists."""
    if entity_type == 'catalog':
        return db.session.query(CMSCatalog).filter_by(id=entity_id, is_head=True).first() is not None
    if entity_type == 'category':
        return db.session.query(CMSCategory).filter_by(id=entity_id, is_head=True).first() is not None
    if entity_type == 'product':
        return db.session.query(CMSProduct).filter_by(id=entity_id, is_head=True).first() is not None
    if entity_type == 'sku':
        return db.session.query(CMSSku).filter_by(id=entity_id).first() is not None
    return False


def _publish_entity(entity_type: str, entity_id: int):
    """Set entity status to published (catalog, category, product). SKU has no status."""
    now = datetime.utcnow()
    if entity_type == 'catalog':
        c = db.session.query(CMSCatalog).filter_by(id=entity_id, is_head=True).first()
        if c:
            c.status = 'published'
            c.live_version = c.version_id or 1
            c.updated_at = now
    elif entity_type == 'category':
        c = db.session.query(CMSCategory).filter_by(id=entity_id, is_head=True).first()
        if c:
            c.status = 'published'
            c.live_version = c.version_id or 1
            c.updated_at = now
    elif entity_type == 'product':
        p = db.session.query(CMSProduct).filter_by(id=entity_id, is_head=True).first()
        if p:
            p.status = 'published'
            p.live_version = p.version_id or 1
            p.updated_at = now
    # sku: no status field, skip


# GET all projects
@cms_project_bp.route("/fetchAll", methods=["GET"])
def get_projects():
    """
    List all CMS projects.
    ---
    tags:
      - CMS Projects
    responses:
      200:
        description: List of projects (id, name, description, status, created_by, created_at)
    """
    projects = CMSProject.query.order_by(CMSProject.created_at.desc()).all()
    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "status": p.status,
            "created_by": p.created_by,
            "created_at": p.created_at.isoformat(),
        }
        for p in projects
    ])


# GET project details
@cms_project_bp.route("/fetch/<int:project_id>", methods=["GET"])
def get_project_details(project_id):
    """
    Get a single project by id.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: project_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Project details
      404:
        description: Project not found
    """
    project = CMSProject.query.get_or_404(project_id)
    return jsonify({
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "status": project.status,
        "created_by": project.created_by,
        "created_at": project.created_at.isoformat(),
    })


# CREATE new project
@cms_project_bp.route("/create", methods=["POST"])
def create_project():
    """
    Create a new CMS project.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - name
          properties:
            name:
              type: string
            description:
              type: string
            created_by:
              type: string
    responses:
      201:
        description: Project created (message, project_id)
      400:
        description: name is required
    """
    data = request.get_json() or {}
    name = data.get("name")
    if not name or not str(name).strip():
        return jsonify({"error": "name is required"}), 400
    project = CMSProject(
        name=str(name).strip(),
        description=data.get("description", ""),
        status="draft",
        created_by=data.get("created_by", "system"),
        created_at=datetime.utcnow()
    )
    db.session.add(project)
    db.session.commit()
    return jsonify({"message": "Project created", "project_id": project.id}), 201


# UPDATE project details
@cms_project_bp.route("/update/<int:project_id>", methods=["PATCH"])
def update_project(project_id):
    data = request.get_json() or {}
    project = CMSProject.query.get_or_404(project_id)
    if "name" in data and data["name"]:
        project.name = data["name"]
    if "description" in data:
        project.description = data["description"]
    if "status" in data:
        project.status = data["status"]
    project.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"message": "Project updated"})


# DELETE project
@cms_project_bp.route("/delete/<int:project_id>", methods=["DELETE"])
def delete_project(project_id):
    project = CMSProject.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "Project deleted"}), 200


# GET export project (for content promotion / backup)
@cms_project_bp.route("/fetch/<int:project_id>/export", methods=["GET"])
def export_project(project_id):
    """
    Export project metadata and asset list as JSON for import in another environment.
    Returns: { project: { name, description, status }, assets: [ { entity_type, entity_id, display_name } ] }
    """
    project = CMSProject.query.get_or_404(project_id)
    assets = CMSProjectAsset.query.filter_by(project_id=project_id).all()
    out_assets = []
    for a in assets:
        if not a.entity_type or a.entity_id is None:
            continue
        display_name = _resolve_display_name(a.entity_type, a.entity_id)
        out_assets.append({
            "entity_type": a.entity_type,
            "entity_id": a.entity_id,
            "display_name": display_name,
        })
    return jsonify({
        "project": {
            "name": project.name,
            "description": project.description or "",
            "status": project.status or "draft",
        },
        "assets": out_assets,
    })


# POST import project (create project and add assets by entity_type/entity_id; skips missing entities)
@cms_project_bp.route("/import", methods=["POST"])
def import_project():
    """
    Create a project from an export payload. Creates project with given name/description,
    then adds each asset by entity_type and entity_id (skips if entity does not exist in this env).
    Body: { project: { name, description? }, assets?: [ { entity_type, entity_id } ] }
    """
    data = request.get_json() or {}
    proj = data.get("project") or {}
    name = (proj.get("name") or "").strip()
    if not name:
        return jsonify({"error": "project.name is required"}), 400
    description = proj.get("description") or ""
    status = proj.get("status") or "draft"
    project = CMSProject(
        name=name,
        description=description,
        status=status,
        created_by=data.get("created_by") or "import",
        created_at=datetime.utcnow(),
    )
    db.session.add(project)
    db.session.commit()
    project_id = project.id
    assets_payload = data.get("assets") or []
    added = 0
    skipped = 0
    for item in assets_payload:
        entity_type = (item.get("entity_type") or "").strip().lower()
        entity_id = item.get("entity_id")
        if entity_type not in ENTITY_TYPES or entity_id is None:
            skipped += 1
            continue
        try:
            entity_id = int(entity_id)
        except (TypeError, ValueError):
            skipped += 1
            continue
        if not _entity_exists(entity_type, entity_id):
            skipped += 1
            continue
        existing = CMSProjectAsset.query.filter_by(
            project_id=project_id, entity_type=entity_type, entity_id=entity_id
        ).first()
        if existing:
            continue
        asset = CMSProjectAsset(
            project_id=project_id,
            entity_type=entity_type,
            entity_id=entity_id,
            status="draft",
        )
        db.session.add(asset)
        added += 1
    db.session.commit()
    return jsonify({
        "message": "Project imported",
        "project_id": project_id,
        "assets_added": added,
        "assets_skipped": skipped,
    }), 201


# GET assets linked to project (includes catalog entity_type, entity_id, display_name)
@cms_project_bp.route("/fetch/<int:project_id>/assets", methods=["GET"])
def get_project_assets(project_id):
    CMSProject.query.get_or_404(project_id)
    assets = CMSProjectAsset.query.filter_by(project_id=project_id).all()
    out = []
    for a in assets:
        item = {
            "id": a.id,
            "content_id": a.content_id,
            "version_id": a.version_id,
            "entity_type": a.entity_type,
            "entity_id": a.entity_id,
            "is_locked": a.is_locked,
            "locked_by": a.locked_by,
            "locked_at": a.locked_at.isoformat() if a.locked_at else None,
            "last_edited_at": a.last_edited_at.isoformat() if a.last_edited_at else None,
            "status": a.status,
        }
        if a.entity_type and a.entity_id is not None:
            item["display_name"] = _resolve_display_name(a.entity_type, a.entity_id)
        else:
            item["display_name"] = f"Content #{a.content_id}" if a.content_id else f"Asset #{a.id}"
        out.append(item)
    return jsonify(out)


# GET project members
@cms_project_bp.route("/fetch/<int:project_id>/members", methods=["GET"])
def get_project_members(project_id):
    """List project members (user_id, role, added_at, optional user name)."""
    CMSProject.query.get_or_404(project_id)
    members = CMSProjectMember.query.filter_by(project_id=project_id).all()
    out = []
    for m in members:
        item = {"id": m.id, "user_id": m.user_id, "role": m.role, "added_at": m.added_at.isoformat() if m.added_at else None}
        try:
            u = db.session.query(CMSUser).filter_by(id=m.user_id).first()
            if u:
                item["user_name"] = u.name
                item["user_email"] = getattr(u, "email", None)
        except Exception:
            pass
        out.append(item)
    return jsonify(out)


# POST add project member
@cms_project_bp.route("/fetch/<int:project_id>/members", methods=["POST"])
def add_project_member(project_id):
    """Add a member to the project (user_id, role)."""
    project = CMSProject.query.get_or_404(project_id)
    data = request.get_json() or {}
    user_id = data.get("user_id")
    role = (data.get("role") or "viewer").strip().lower() or "viewer"
    if user_id is None:
        return jsonify({"error": "user_id is required"}), 400
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({"error": "user_id must be an integer"}), 400
    existing = CMSProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()
    if existing:
        return jsonify({"error": "User already in project", "member_id": existing.id}), 409
    member = CMSProjectMember(project_id=project_id, user_id=user_id, role=role)
    db.session.add(member)
    db.session.commit()
    return jsonify({"id": member.id, "user_id": member.user_id, "role": member.role}), 201


# DELETE remove project member
@cms_project_bp.route("/fetch/<int:project_id>/members/<int:member_id>", methods=["DELETE"])
def remove_project_member(project_id, member_id):
    """Remove a member from the project."""
    CMSProject.query.get_or_404(project_id)
    member = CMSProjectMember.query.filter_by(id=member_id, project_id=project_id).first()
    if not member:
        return jsonify({"error": "Member not found in this project"}), 404
    db.session.delete(member)
    db.session.commit()
    return jsonify({"message": "Member removed"}), 200


# POST add asset to project (catalog entity: entity_type + entity_id)
@cms_project_bp.route("/fetch/<int:project_id>/assets", methods=["POST"])
def add_project_asset(project_id):
    """
    Add a catalog entity as an asset to the project.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: project_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - entity_type
            - entity_id
          properties:
            entity_type:
              type: string
              enum: [catalog, category, product, sku]
            entity_id:
              type: integer
    responses:
      201:
        description: Asset added (id, entity_type, entity_id, display_name, status)
      400:
        description: Invalid entity_type or entity_id
      404:
        description: Entity not found
      409:
        description: Asset already in project
    """
    project = CMSProject.query.get_or_404(project_id)
    data = request.get_json() or {}
    entity_type = (data.get("entity_type") or "").strip().lower()
    entity_id = data.get("entity_id")
    if entity_id is not None:
        try:
            entity_id = int(entity_id)
        except (TypeError, ValueError):
            return jsonify({"error": "entity_id must be an integer"}), 400
    if not entity_type or entity_type not in ENTITY_TYPES:
        return jsonify({"error": "entity_type must be one of: catalog, category, product, sku"}), 400
    if entity_id is None:
        return jsonify({"error": "entity_id is required"}), 400
    if not _entity_exists(entity_type, entity_id):
        return jsonify({"error": f"{entity_type} with id {entity_id} not found"}), 404
    existing = CMSProjectAsset.query.filter_by(
        project_id=project_id, entity_type=entity_type, entity_id=entity_id
    ).first()
    if existing:
        return jsonify({"error": "Asset already in project", "asset_id": existing.id}), 409
    asset = CMSProjectAsset(
        project_id=project_id,
        entity_type=entity_type,
        entity_id=entity_id,
        status="draft",
    )
    db.session.add(asset)
    db.session.commit()
    display_name = _resolve_display_name(entity_type, entity_id)
    return jsonify({
        "id": asset.id,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "display_name": display_name,
        "status": asset.status,
    }), 201


# DELETE remove asset from project (releases lock if any)
@cms_project_bp.route("/fetch/<int:project_id>/assets/<int:asset_id>", methods=["DELETE"])
def remove_project_asset(project_id, asset_id):
    """
    Remove an asset from the project and release any lock on it.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: project_id
        in: path
        type: integer
        required: true
      - name: asset_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Asset removed
      404:
        description: Asset not found in this project
    """
    project = CMSProject.query.get_or_404(project_id)
    asset = CMSProjectAsset.query.filter_by(id=asset_id, project_id=project_id).first()
    if not asset:
        return jsonify({"error": "Asset not found in this project"}), 404
    # Release any active lock for this asset
    CMSLock.query.filter_by(
        project_id=project_id,
        entity_type=asset.entity_type,
        entity_id=asset.entity_id,
        status="active",
    ).update({"status": "released", "released_at": datetime.utcnow()})
    db.session.delete(asset)
    db.session.commit()
    return jsonify({"message": "Asset removed"}), 200


# PATCH asset state inside project
@cms_project_bp.route("/update/<int:asset_id>", methods=["PATCH"])
def update_asset(asset_id):
    data = request.json or {}
    asset = CMSProjectAsset.query.get_or_404(asset_id)
    if "status" in data:
        asset.status = data["status"]
    asset.last_edited_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"message": "Asset status updated"})


# POST lock an asset in the project (entity_type + entity_id; asset must be in project)
@cms_project_bp.route("/lock", methods=["POST"])
def lock_asset():
    """
    Acquire a lock on a catalog entity in the context of a project.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - project_id
            - entity_type
            - entity_id
          properties:
            project_id:
              type: integer
            entity_type:
              type: string
              enum: [catalog, category, product, sku]
            entity_id:
              type: integer
            user_id:
              type: integer
    responses:
      201:
        description: Lock acquired (lock_id, project_id, entity_type, entity_id, locked_by, acquired_at)
      404:
        description: Asset not in project
      409:
        description: Already locked
    """
    data = request.get_json() or {}
    project_id = data.get("project_id")
    entity_type = (data.get("entity_type") or "").strip().lower()
    entity_id = data.get("entity_id")
    user_id = data.get("user_id")
    if project_id is None:
        return jsonify({"error": "project_id is required"}), 400
    try:
        project_id = int(project_id)
    except (TypeError, ValueError):
        return jsonify({"error": "project_id must be an integer"}), 400
    if entity_type not in ENTITY_TYPES or entity_id is None:
        return jsonify({"error": "entity_type (catalog|category|product|sku) and entity_id required"}), 400
    try:
        entity_id = int(entity_id)
    except (TypeError, ValueError):
        return jsonify({"error": "entity_id must be an integer"}), 400
    project = CMSProject.query.get_or_404(project_id)
    asset = CMSProjectAsset.query.filter_by(
        project_id=project_id, entity_type=entity_type, entity_id=entity_id
    ).first()
    if not asset:
        return jsonify({"error": "Asset not in project; add asset first"}), 404
    existing = CMSLock.query.filter_by(
        project_id=project_id, entity_type=entity_type, entity_id=entity_id, status="active"
    ).first()
    if existing:
        return jsonify({"error": "Already locked", "lock_id": existing.id}), 409
    now = datetime.utcnow()
    lock = CMSLock(
        project_id=project_id,
        entity_type=entity_type,
        entity_id=entity_id,
        locked_by=user_id,
        status="active",
        acquired_at=now,
    )
    db.session.add(lock)
    asset.is_locked = True
    asset.locked_by = user_id
    asset.locked_at = now
    db.session.commit()
    return jsonify({
        "lock_id": lock.id,
        "project_id": project_id,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "locked_by": user_id,
        "acquired_at": now.isoformat(),
    }), 201


# POST unlock an asset (by lock_id or project_id + entity_type + entity_id)
@cms_project_bp.route("/unlock", methods=["POST"])
def unlock_asset():
    """
    Release a lock on a catalog entity.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: body
        in: body
        schema:
          type: object
          properties:
            lock_id:
              type: integer
            project_id:
              type: integer
            entity_type:
              type: string
              enum: [catalog, category, product, sku]
            entity_id:
              type: integer
          description: Provide lock_id OR (project_id, entity_type, entity_id)
    responses:
      200:
        description: Lock released
      404:
        description: Lock not found or already released
    """
    data = request.get_json() or {}
    lock_id = data.get("lock_id")
    project_id = data.get("project_id")
    entity_type = (data.get("entity_type") or "").strip().lower() if data.get("entity_type") else None
    entity_id = data.get("entity_id")
    now = datetime.utcnow()
    if lock_id is not None:
        try:
            lock_id = int(lock_id)
        except (TypeError, ValueError):
            return jsonify({"error": "lock_id must be an integer"}), 400
        lock = CMSLock.query.filter_by(id=lock_id, status="active").first()
        if not lock:
            return jsonify({"error": "Lock not found or already released"}), 404
        lock.status = "released"
        lock.released_at = now
        pid, etype, eid = lock.project_id, lock.entity_type, lock.entity_id
    else:
        if project_id is None or not entity_type or entity_id is None:
            return jsonify({"error": "lock_id or (project_id, entity_type, entity_id) required"}), 400
        try:
            project_id, entity_id = int(project_id), int(entity_id)
        except (TypeError, ValueError):
            return jsonify({"error": "project_id and entity_id must be integers"}), 400
        lock = CMSLock.query.filter_by(
            project_id=project_id, entity_type=entity_type, entity_id=entity_id, status="active"
        ).first()
        if not lock:
            return jsonify({"error": "Lock not found or already released"}), 404
        lock.status = "released"
        lock.released_at = now
        pid, etype, eid = project_id, entity_type, entity_id
    asset = CMSProjectAsset.query.filter_by(
        project_id=pid, entity_type=etype, entity_id=eid
    ).first()
    if asset:
        asset.is_locked = False
        asset.locked_by = None
        asset.locked_at = None
    db.session.commit()
    return jsonify({"message": "Lock released", "lock_id": lock.id}), 200


# GET active locks for a project
@cms_project_bp.route("/fetch/<int:project_id>/locks", methods=["GET"])
def get_project_locks(project_id):
    """
    List active locks for the project.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: project_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: List of locks (id, entity_type, entity_id, display_name, locked_by, acquired_at)
    """
    CMSProject.query.get_or_404(project_id)
    locks = CMSLock.query.filter_by(project_id=project_id, status="active").all()
    out = []
    for l in locks:
        item = {
            "id": l.id,
            "entity_type": l.entity_type,
            "entity_id": l.entity_id,
            "locked_by": l.locked_by,
            "acquired_at": l.acquired_at.isoformat() if l.acquired_at else None,
        }
        if l.entity_type and l.entity_id is not None:
            item["display_name"] = _resolve_display_name(l.entity_type, l.entity_id)
        out.append(item)
    return jsonify(out)


# POST submit project for approval (draft → in_review)
@cms_project_bp.route("/fetch/<int:project_id>/submit", methods=["POST"])
def submit_project(project_id):
    """
    Submit project for approval (status draft → in_review).
    ---
    tags:
      - CMS Projects
    parameters:
      - name: project_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Project submitted for approval
      400:
        description: Project status is not draft
    """
    project = CMSProject.query.get_or_404(project_id)
    if (project.status or PROJECT_STATUS_DRAFT) != PROJECT_STATUS_DRAFT:
        return jsonify({"error": "Only draft projects can be submitted for approval"}), 400
    project.status = PROJECT_STATUS_IN_REVIEW
    project.updated_at = datetime.utcnow()
    db.session.add(CMSProjectLog(
        project_id=project_id,
        user_id=project.created_by,
        action="submit",
        message="Submitted for approval",
        timestamp=datetime.utcnow(),
    ))
    db.session.commit()
    return jsonify({"message": "Project submitted for approval", "status": project.status}), 200


# POST approve project (in_review → approved)
@cms_project_bp.route("/fetch/<int:project_id>/approve", methods=["POST"])
def approve_project(project_id):
    """
    Approve project (status in_review → approved). Requires approve permission when ENFORCE_CMS_AUTH.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: project_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Project approved
      400:
        description: Project status is not in_review
    """
    resp, code = require_can_approve()
    if resp is not None:
        return resp, code
    project = CMSProject.query.get_or_404(project_id)
    if (project.status or "") != PROJECT_STATUS_IN_REVIEW:
        return jsonify({"error": "Only projects in review can be approved"}), 400
    project.status = PROJECT_STATUS_APPROVED
    project.updated_at = datetime.utcnow()
    user_id, _ = get_current_user_from_request()
    db.session.add(CMSProjectLog(
        project_id=project_id,
        user_id=user_id or project.created_by,
        action="approve",
        message="Approved",
        timestamp=datetime.utcnow(),
    ))
    db.session.commit()
    return jsonify({"message": "Project approved", "status": project.status}), 200


# POST publish all catalog assets in the project
@cms_project_bp.route("/fetch/<int:project_id>/publish", methods=["POST"])
def publish_project(project_id):
    """
    Publish all catalog entities (catalog, category, product) linked to the project.
    When ENFORCE_CMS_AUTH is true, project status should be approved or draft.
    ---
    tags:
      - CMS Projects
    parameters:
      - name: project_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Project published; list of published entities
    """
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    project = CMSProject.query.get_or_404(project_id)
    from flask import current_app
    if current_app.config.get("ENFORCE_CMS_AUTH"):
        status = project.status or PROJECT_STATUS_DRAFT
        if status not in (PROJECT_STATUS_APPROVED, PROJECT_STATUS_DRAFT):
            return jsonify({"error": "Project must be approved (or draft) to publish"}), 400
    assets = CMSProjectAsset.query.filter_by(project_id=project_id).filter(
        CMSProjectAsset.entity_type.isnot(None),
        CMSProjectAsset.entity_id.isnot(None),
    ).all()
    user_id, _ = get_current_user_from_request()
    published = []
    for a in assets:
        if a.entity_type and a.entity_id is not None and a.entity_type in ('catalog', 'category', 'product'):
            _publish_entity(a.entity_type, a.entity_id)
            display_name = _resolve_display_name(a.entity_type, a.entity_id)
            log_publish(a.entity_type, a.entity_id, user_id=user_id or project.created_by, project_id=project_id, display_name=display_name)
            published.append({"entity_type": a.entity_type, "entity_id": a.entity_id})
    db.session.commit()
    log = CMSProjectLog(
        project_id=project_id,
        user_id=user_id or project.created_by,
        action="publish",
        message=f"Published {len(published)} assets",
        timestamp=datetime.utcnow(),
    )
    db.session.add(log)
    project.status = PROJECT_STATUS_PUBLISHED
    project.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({
        "message": f"Project published; {len(published)} entities set to published",
        "published": published,
    }), 200


# GET project logs
@cms_project_bp.route("/fetch/<int:project_id>/logs", methods=["GET"])
def get_logs(project_id):
    logs = CMSProjectLog.query.filter_by(project_id=project_id).order_by(CMSProjectLog.timestamp.desc()).all()
    return jsonify([
        {
            "user": l.user_id,
            "action": l.action,
            "message": l.message,
            "timestamp": l.timestamp.strftime("%Y-%m-%d %H:%M"),
        }
        for l in logs
    ])


# POST new log to project
@cms_project_bp.route("/update/<int:project_id>/logs", methods=["POST"])
def create_log(project_id):
    data = request.json
    log = CMSProjectLog(
        project_id=project_id,
        user_id=data.get("user_id", "system"),
        action=data["action"],
        message=data["message"],
        timestamp=datetime.utcnow()
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({"message": "Log created"})
