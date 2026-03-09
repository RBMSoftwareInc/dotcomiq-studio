"""
CMS Catalog APIs: catalogs, categories, products, SKUs CRUD and publish/unpublish.
All routes are under prefix /api/v1/cms.
"""
import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from sqlalchemy.orm import Session
from datetime import datetime

from db.cms_catalog_models import CMSImage, CMSSku, CMSProduct, CMSCategory, CMSCatalog
from db.cms_models import CMSAuditLog, CMSPublishSchedule
from extensions import db
from cms.permissions import require_can_edit_entity, require_can_publish, get_current_user_from_request
from cms.audit import log_publish

cms_api_bp = Blueprint('cms_api', __name__)

session: Session = db.session


def _catalog_to_json(c):
    return {
        "id": c.id,
        "name": c.name,
        "status": c.status,
        "dynamic_attributes": c.dynamic_attributes or {},
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


def _category_to_json(cat):
    return {
        "id": cat.id,
        "catalog_id": cat.catalog_id,
        "name": cat.name,
        "description": cat.description,
        "status": getattr(cat, "status", None),
        "dynamic_attributes": cat.dynamic_attributes or {},
    }


def _product_to_json(p):
    return {
        "id": p.id,
        "category_id": p.category_id,
        "name": p.name,
        "description": p.description,
        "rating": p.rating,
        "popularity": p.popularity,
        "status": getattr(p, "status", None),
        "dynamic_attributes": p.dynamic_attributes or {},
    }


def _sku_to_json(sku):
    return {
        "id": sku.id,
        "product_id": sku.product_id,
        "sku_code": sku.sku_code,
        "price": sku.price,
        "stock": sku.stock,
        "dynamic_attributes": sku.dynamic_attributes or {},
    }


# ---------- Catalogs ----------
# Get all catalogs (filterable by status)
@cms_api_bp.route('/catalogs', methods=['GET'])
def get_catalogs():
    """
    List all catalogs (head versions). Optional query param status.
    ---
    tags:
      - CMS Catalog
    parameters:
      - name: status
        in: query
        type: string
        description: Filter by status (draft, published)
    responses:
      200:
        description: List of catalogs (id, name, status, dynamic_attributes, created_at)
    """
    status = request.args.get('status')
    query = session.query(CMSCatalog).filter_by(is_head=True)
    if status:
        query = query.filter_by(status=status)
    catalogs = query.all()
    return jsonify([_catalog_to_json(c) for c in catalogs])


# Get catalog by id
@cms_api_bp.route('/catalogs/<int:catalog_id>', methods=['GET'])
def get_catalog(catalog_id):
    """
    Get a single catalog by id.
    ---
    tags:
      - CMS Catalog
    parameters:
      - name: catalog_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Catalog details
      404:
        description: Catalog not found
    """
    catalog = session.query(CMSCatalog).filter_by(id=catalog_id, is_head=True).first()
    if not catalog:
        return jsonify({"error": "Catalog not found"}), 404
    return jsonify(_catalog_to_json(catalog))


# Create catalog
@cms_api_bp.route('/catalogs', methods=['POST'])
def create_catalog():
    """
    Create a new catalog.
    ---
    tags:
      - CMS Catalog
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
            status:
              type: string
            dynamic_attributes:
              type: object
    responses:
      201:
        description: Catalog created (id, name)
      400:
        description: name is required
    """
    data = request.get_json() or {}
    name = data.get("name")
    if not name:
        return jsonify({"error": "name is required"}), 400
    catalog = CMSCatalog(
        name=name,
        status=data.get("status", "draft"),
        is_head=True,
        dynamic_attributes=data.get("dynamic_attributes") or {},
    )
    session.add(catalog)
    session.commit()
    return jsonify({"id": catalog.id, "name": catalog.name}), 201


# Update catalog
@cms_api_bp.route('/catalogs/<int:catalog_id>', methods=['PUT'])
def update_catalog(catalog_id):
    resp, code = require_can_edit_entity("catalog", catalog_id)
    if resp is not None:
        return resp, code
    catalog = session.query(CMSCatalog).filter_by(id=catalog_id, is_head=True).first()
    if not catalog:
        return jsonify({"error": "Catalog not found"}), 404
    data = request.get_json() or {}
    if "name" in data:
        catalog.name = data["name"]
    if "status" in data:
        catalog.status = data["status"]
    if "dynamic_attributes" in data:
        catalog.dynamic_attributes = data["dynamic_attributes"]
    catalog.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_catalog_to_json(catalog))


# Delete catalog (soft: set is_head=False or delete; we do hard delete for simplicity)
@cms_api_bp.route('/catalogs/<int:catalog_id>', methods=['DELETE'])
def delete_catalog(catalog_id):
    resp, code = require_can_edit_entity("catalog", catalog_id)
    if resp is not None:
        return resp, code
    catalog = session.query(CMSCatalog).filter_by(id=catalog_id).first()
    if not catalog:
        return jsonify({"error": "Catalog not found"}), 404
    session.delete(catalog)
    session.commit()
    return jsonify({"message": "Catalog deleted"}), 200


# Publish catalog (set status=published, live_version=current)
@cms_api_bp.route('/catalogs/<int:catalog_id>/publish', methods=['POST'])
def publish_catalog(catalog_id):
    """
    Publish a catalog (set status to published).
    ---
    tags:
      - CMS Catalog
    parameters:
      - name: catalog_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Catalog published
      404:
        description: Catalog not found
    """
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    catalog = session.query(CMSCatalog).filter_by(id=catalog_id, is_head=True).first()
    if not catalog:
        return jsonify({"error": "Catalog not found"}), 404
    live_before = getattr(catalog, "live_version", None)
    catalog.status = "published"
    catalog.live_version = catalog.version_id or 1
    catalog.updated_at = datetime.utcnow()
    user_id, _ = get_current_user_from_request()
    log_publish("catalog", catalog_id, user_id=user_id, display_name=catalog.name,
                live_version_before=live_before, live_version_after=catalog.live_version)
    session.commit()
    return jsonify(_catalog_to_json(catalog))


# Rollback catalog (revert to previous live version)
@cms_api_bp.route('/catalogs/<int:catalog_id>/rollback', methods=['POST'])
def rollback_catalog(catalog_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    catalog = session.query(CMSCatalog).filter_by(id=catalog_id, is_head=True).first()
    if not catalog:
        return jsonify({"error": "Catalog not found"}), 404
    last = session.query(CMSAuditLog).filter_by(
        entity_type="catalog", entity_id=catalog_id, action="publish"
    ).order_by(CMSAuditLog.timestamp.desc()).first()
    if not last or not last.meta_data or "live_version_before" not in last.meta_data:
        return jsonify({"error": "No previous publish to rollback"}), 400
    catalog.live_version = last.meta_data["live_version_before"]
    catalog.status = "draft"
    catalog.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_catalog_to_json(catalog))


# Unpublish catalog (set status=draft)
@cms_api_bp.route('/catalogs/<int:catalog_id>/unpublish', methods=['POST'])
def unpublish_catalog(catalog_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    catalog = session.query(CMSCatalog).filter_by(id=catalog_id, is_head=True).first()
    if not catalog:
        return jsonify({"error": "Catalog not found"}), 404
    catalog.status = "draft"
    catalog.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_catalog_to_json(catalog))


@cms_api_bp.route('/stores', methods=['GET'])
def get_store_list():
    # We assume Catalog.dynamic_attributes["industry"] stores the store name
    catalogs = session.query(CMSCatalog).filter_by(is_head=True)
    store_map = {}

    for cat in catalogs:
        store_name = cat.dynamic_attributes.get("industry", "Unknown Store")
        if store_name not in store_map:
            store_map[store_name] = []
        store_map[store_name].append({
            "catalog_id": cat.id,
            "catalog_name": cat.name
        })

    return jsonify([
        {"store": store, "catalogs": catalogs}
        for store, catalogs in store_map.items()
    ])


# ---------- Categories ----------
@cms_api_bp.route('/catalogs/<int:catalog_id>/categories', methods=['GET'])
def get_categories(catalog_id):
    categories = session.query(CMSCategory).filter_by(catalog_id=catalog_id, is_head=True).all()
    return jsonify([_category_to_json(cat) for cat in categories])


@cms_api_bp.route('/categories/<int:category_id>', methods=['GET'])
def get_category(category_id):
    cat = session.query(CMSCategory).filter_by(id=category_id, is_head=True).first()
    if not cat:
        return jsonify({"error": "Category not found"}), 404
    return jsonify(_category_to_json(cat))


@cms_api_bp.route('/catalogs/<int:catalog_id>/categories', methods=['POST'])
def create_category(catalog_id):
    data = request.get_json() or {}
    name = data.get("name")
    if not name:
        return jsonify({"error": "name is required"}), 400
    cat = CMSCategory(
        catalog_id=catalog_id,
        name=name,
        description=data.get("description"),
        is_head=True,
        status="draft",
        dynamic_attributes=data.get("dynamic_attributes") or {},
    )
    session.add(cat)
    session.commit()
    return jsonify({"id": cat.id, "name": cat.name}), 201


@cms_api_bp.route('/categories/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    resp, code = require_can_edit_entity("category", category_id)
    if resp is not None:
        return resp, code
    cat = session.query(CMSCategory).filter_by(id=category_id, is_head=True).first()
    if not cat:
        return jsonify({"error": "Category not found"}), 404
    data = request.get_json() or {}
    if "name" in data:
        cat.name = data["name"]
    if "description" in data:
        cat.description = data["description"]
    if "dynamic_attributes" in data:
        cat.dynamic_attributes = data["dynamic_attributes"]
    cat.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_category_to_json(cat))


@cms_api_bp.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    resp, code = require_can_edit_entity("category", category_id)
    if resp is not None:
        return resp, code
    cat = session.query(CMSCategory).filter_by(id=category_id).first()
    if not cat:
        return jsonify({"error": "Category not found"}), 404
    session.delete(cat)
    session.commit()
    return jsonify({"message": "Category deleted"}), 200


@cms_api_bp.route('/categories/<int:category_id>/publish', methods=['POST'])
def publish_category(category_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    cat = session.query(CMSCategory).filter_by(id=category_id, is_head=True).first()
    if not cat:
        return jsonify({"error": "Category not found"}), 404
    live_before = getattr(cat, "live_version", None)
    cat.status = "published"
    cat.live_version = cat.version_id or 1
    cat.updated_at = datetime.utcnow()
    user_id, _ = get_current_user_from_request()
    log_publish("category", category_id, user_id=user_id, display_name=cat.name,
                live_version_before=live_before, live_version_after=cat.live_version)
    session.commit()
    return jsonify(_category_to_json(cat))


@cms_api_bp.route('/categories/<int:category_id>/rollback', methods=['POST'])
def rollback_category(category_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    cat = session.query(CMSCategory).filter_by(id=category_id, is_head=True).first()
    if not cat:
        return jsonify({"error": "Category not found"}), 404
    last = session.query(CMSAuditLog).filter_by(
        entity_type="category", entity_id=category_id, action="publish"
    ).order_by(CMSAuditLog.timestamp.desc()).first()
    if not last or not last.meta_data or "live_version_before" not in last.meta_data:
        return jsonify({"error": "No previous publish to rollback"}), 400
    cat.live_version = last.meta_data["live_version_before"]
    cat.status = "draft"
    cat.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_category_to_json(cat))


@cms_api_bp.route('/categories/<int:category_id>/unpublish', methods=['POST'])
def unpublish_category(category_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    cat = session.query(CMSCategory).filter_by(id=category_id, is_head=True).first()
    if not cat:
        return jsonify({"error": "Category not found"}), 404
    cat.status = "draft"
    cat.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_category_to_json(cat))


# ---------- Products ----------
@cms_api_bp.route('/categories/<int:category_id>/products', methods=['GET'])
def get_products(category_id):
    products = session.query(CMSProduct).filter_by(category_id=category_id, is_head=True).all()
    return jsonify([_product_to_json(p) for p in products])


@cms_api_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    p = session.query(CMSProduct).filter_by(id=product_id, is_head=True).first()
    if not p:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(_product_to_json(p))


@cms_api_bp.route('/categories/<int:category_id>/products', methods=['POST'])
def create_product(category_id):
    data = request.get_json() or {}
    name = data.get("name")
    if not name:
        return jsonify({"error": "name is required"}), 400
    p = CMSProduct(
        category_id=category_id,
        name=name,
        description=data.get("description"),
        rating=float(data.get("rating", 0) or 0),
        popularity=int(data.get("popularity", 0) or 0),
        is_head=True,
        status="draft",
        dynamic_attributes=data.get("dynamic_attributes") or {},
    )
    session.add(p)
    session.commit()
    return jsonify({"id": p.id, "name": p.name}), 201


@cms_api_bp.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    resp, code = require_can_edit_entity("product", product_id)
    if resp is not None:
        return resp, code
    p = session.query(CMSProduct).filter_by(id=product_id, is_head=True).first()
    if not p:
        return jsonify({"error": "Product not found"}), 404
    data = request.get_json() or {}
    if "name" in data:
        p.name = data["name"]
    if "description" in data:
        p.description = data["description"]
    if "rating" in data:
        p.rating = float(data["rating"])
    if "popularity" in data:
        p.popularity = int(data["popularity"])
    if "dynamic_attributes" in data:
        p.dynamic_attributes = data["dynamic_attributes"]
    p.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_product_to_json(p))


@cms_api_bp.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    resp, code = require_can_edit_entity("product", product_id)
    if resp is not None:
        return resp, code
    p = session.query(CMSProduct).filter_by(id=product_id).first()
    if not p:
        return jsonify({"error": "Product not found"}), 404
    session.delete(p)
    session.commit()
    return jsonify({"message": "Product deleted"}), 200


@cms_api_bp.route('/products/<int:product_id>/publish', methods=['POST'])
def publish_product(product_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    p = session.query(CMSProduct).filter_by(id=product_id, is_head=True).first()
    if not p:
        return jsonify({"error": "Product not found"}), 404
    live_before = getattr(p, "live_version", None)
    p.status = "published"
    p.live_version = p.version_id or 1
    p.updated_at = datetime.utcnow()
    user_id, _ = get_current_user_from_request()
    log_publish("product", product_id, user_id=user_id, display_name=p.name,
                live_version_before=live_before, live_version_after=p.live_version)
    session.commit()
    return jsonify(_product_to_json(p))


@cms_api_bp.route('/products/<int:product_id>/rollback', methods=['POST'])
def rollback_product(product_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    p = session.query(CMSProduct).filter_by(id=product_id, is_head=True).first()
    if not p:
        return jsonify({"error": "Product not found"}), 404
    last = session.query(CMSAuditLog).filter_by(
        entity_type="product", entity_id=product_id, action="publish"
    ).order_by(CMSAuditLog.timestamp.desc()).first()
    if not last or not last.meta_data or "live_version_before" not in last.meta_data:
        return jsonify({"error": "No previous publish to rollback"}), 400
    p.live_version = last.meta_data["live_version_before"]
    p.status = "draft"
    p.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_product_to_json(p))


@cms_api_bp.route('/products/<int:product_id>/unpublish', methods=['POST'])
def unpublish_product(product_id):
    resp, code = require_can_publish()
    if resp is not None:
        return resp, code
    p = session.query(CMSProduct).filter_by(id=product_id, is_head=True).first()
    if not p:
        return jsonify({"error": "Product not found"}), 404
    p.status = "draft"
    p.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_product_to_json(p))


# ---------- SKUs ----------
@cms_api_bp.route('/products/<int:product_id>/skus', methods=['GET'])
def get_skus(product_id):
    skus = session.query(CMSSku).filter_by(product_id=product_id, is_head=True).all()
    return jsonify([_sku_to_json(sku) for sku in skus])


@cms_api_bp.route('/skus/<int:sku_id>', methods=['GET'])
def get_sku(sku_id):
    sku = session.query(CMSSku).filter_by(id=sku_id, is_head=True).first()
    if not sku:
        return jsonify({"error": "SKU not found"}), 404
    return jsonify(_sku_to_json(sku))


@cms_api_bp.route('/products/<int:product_id>/skus', methods=['POST'])
def create_sku(product_id):
    data = request.get_json() or {}
    sku_code = data.get("sku_code")
    if not sku_code:
        return jsonify({"error": "sku_code is required"}), 400
    sku = CMSSku(
        product_id=product_id,
        sku_code=sku_code,
        price=float(data.get("price")) if data.get("price") is not None else None,
        stock=int(data.get("stock")) if data.get("stock") is not None else None,
        is_head=True,
        status="draft",
        dynamic_attributes=data.get("dynamic_attributes") or {},
    )
    session.add(sku)
    session.commit()
    return jsonify({"id": sku.id, "sku_code": sku.sku_code}), 201


@cms_api_bp.route('/skus/<int:sku_id>', methods=['PUT'])
def update_sku(sku_id):
    resp, code = require_can_edit_entity("sku", sku_id)
    if resp is not None:
        return resp, code
    sku = session.query(CMSSku).filter_by(id=sku_id, is_head=True).first()
    if not sku:
        return jsonify({"error": "SKU not found"}), 404
    data = request.get_json() or {}
    if "sku_code" in data:
        sku.sku_code = data["sku_code"]
    if "price" in data:
        sku.price = float(data["price"]) if data["price"] is not None else None
    if "stock" in data:
        sku.stock = int(data["stock"]) if data["stock"] is not None else None
    if "dynamic_attributes" in data:
        sku.dynamic_attributes = data["dynamic_attributes"]
    sku.updated_at = datetime.utcnow()
    session.commit()
    return jsonify(_sku_to_json(sku))


@cms_api_bp.route('/skus/<int:sku_id>', methods=['DELETE'])
def delete_sku(sku_id):
    resp, code = require_can_edit_entity("sku", sku_id)
    if resp is not None:
        return resp, code
    sku = session.query(CMSSku).filter_by(id=sku_id).first()
    if not sku:
        return jsonify({"error": "SKU not found"}), 404
    session.delete(sku)
    session.commit()
    return jsonify({"message": "SKU deleted"}), 200


# ---------- Asset upload and product images ----------
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'}


def _allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@cms_api_bp.route('/assets/upload', methods=['POST'])
def upload_asset():
    """
    Upload an image file. multipart/form-data with key 'file'.
    Returns { url } for linking to product/SKU images.
    """
    if 'file' not in request.files:
        return jsonify({"error": "no file in request (use key 'file')"}), 400
    file = request.files['file']
    if not file or not file.filename:
        return jsonify({"error": "no file selected"}), 400
    if not _allowed_file(file.filename):
        return jsonify({"error": f"allowed extensions: {', '.join(ALLOWED_EXTENSIONS)}"}), 400
    upload_dir = os.path.join(current_app.root_path, current_app.config.get('UPLOAD_FOLDER', 'static/uploads'))
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.rsplit('.', 1)[1].lower()
    safe_name = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(upload_dir, safe_name)
    file.save(path)
    url = f"/static/uploads/{safe_name}"
    return jsonify({"url": url}), 201


@cms_api_bp.route('/products/<int:product_id>/images', methods=['GET'])
def get_images(product_id):
    sku_id = request.args.get('sku_id', type=int) or request.args.get('sku_id')
    query = session.query(CMSImage).filter_by(product_id=product_id, is_head=True)
    if sku_id:
        query = query.filter_by(sku_id=int(sku_id))
    images = query.all()
    return jsonify([{
        "id": img.id,
        "url": img.url,
        "alt_text": img.alt_text,
        "is_primary": img.is_primary
    } for img in images])


@cms_api_bp.route('/products/<int:product_id>/images', methods=['POST'])
def add_product_image(product_id):
    """
    Link an image to a product (and optionally a SKU). Body: { url, sku_id?, alt_text?, is_primary? }.
    url can be from /assets/upload or external.
    """
    product = session.query(CMSProduct).filter_by(id=product_id, is_head=True).first()
    if not product:
        return jsonify({"error": "Product not found"}), 404
    data = request.get_json() or {}
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify({"error": "url is required"}), 400
    sku_id = data.get("sku_id")
    if sku_id is not None:
        try:
            sku_id = int(sku_id)
        except (TypeError, ValueError):
            sku_id = None
        if sku_id is not None:
            sku = session.query(CMSSku).filter_by(id=sku_id, product_id=product_id).first()
            if not sku:
                return jsonify({"error": "SKU not found for this product"}), 404
    alt_text = (data.get("alt_text") or "").strip() or None
    is_primary = bool(data.get("is_primary"))
    img = CMSImage(
        product_id=product_id,
        sku_id=sku_id,
        url=url,
        alt_text=alt_text,
        is_primary=is_primary,
        is_head=True,
        status='draft',
    )
    session.add(img)
    session.commit()
    return jsonify({
        "id": img.id,
        "product_id": product_id,
        "sku_id": sku_id,
        "url": img.url,
        "alt_text": img.alt_text,
        "is_primary": img.is_primary,
    }), 201


# ---------- Scheduled publish / unpublish ----------
def _parse_scheduled_at():
    data = request.get_json() or {}
    scheduled_at = data.get("scheduled_at")
    if not scheduled_at:
        return None, jsonify({"error": "scheduled_at required (ISO datetime)"}), 400
    try:
        dt = datetime.fromisoformat(scheduled_at.replace("Z", "+00:00"))
        return dt, None
    except Exception:
        return None, jsonify({"error": "scheduled_at must be valid ISO datetime (e.g. 2025-12-01T10:00:00)"}), 400


@cms_api_bp.route('/catalogs/<int:catalog_id>/schedule-publish', methods=['POST'])
def schedule_publish_catalog(catalog_id):
    dt, err_resp = _parse_scheduled_at()
    if err_resp is not None:
        return err_resp
    catalog = session.query(CMSCatalog).filter_by(id=catalog_id, is_head=True).first()
    if not catalog:
        return jsonify({"error": "Catalog not found"}), 404
    s = CMSPublishSchedule(entity_type="catalog", entity_id=catalog_id, action="publish", scheduled_at=dt)
    db.session.add(s)
    session.commit()
    return jsonify({"id": s.id, "entity_type": "catalog", "entity_id": catalog_id, "action": "publish", "scheduled_at": dt.isoformat()}), 201


@cms_api_bp.route('/categories/<int:category_id>/schedule-publish', methods=['POST'])
def schedule_publish_category(category_id):
    dt, err_resp = _parse_scheduled_at()
    if err_resp is not None:
        return err_resp
    cat = session.query(CMSCategory).filter_by(id=category_id, is_head=True).first()
    if not cat:
        return jsonify({"error": "Category not found"}), 404
    s = CMSPublishSchedule(entity_type="category", entity_id=category_id, action="publish", scheduled_at=dt)
    db.session.add(s)
    session.commit()
    return jsonify({"id": s.id, "entity_type": "category", "entity_id": category_id, "action": "publish", "scheduled_at": dt.isoformat()}), 201


@cms_api_bp.route('/products/<int:product_id>/schedule-publish', methods=['POST'])
def schedule_publish_product(product_id):
    dt, err_resp = _parse_scheduled_at()
    if err_resp is not None:
        return err_resp
    p = session.query(CMSProduct).filter_by(id=product_id, is_head=True).first()
    if not p:
        return jsonify({"error": "Product not found"}), 404
    s = CMSPublishSchedule(entity_type="product", entity_id=product_id, action="publish", scheduled_at=dt)
    db.session.add(s)
    session.commit()
    return jsonify({"id": s.id, "entity_type": "product", "entity_id": product_id, "action": "publish", "scheduled_at": dt.isoformat()}), 201


@cms_api_bp.route('/scheduled', methods=['GET'])
def list_scheduled():
    items = db.session.query(CMSPublishSchedule).filter_by(applied_at=None).order_by(CMSPublishSchedule.scheduled_at).all()
    return jsonify([{
        "id": x.id, "entity_type": x.entity_type, "entity_id": x.entity_id,
        "action": x.action, "scheduled_at": x.scheduled_at.isoformat() if x.scheduled_at else None,
        "applied_at": x.applied_at.isoformat() if x.applied_at else None,
    } for x in items])


@cms_api_bp.route('/scheduled/apply', methods=['POST'])
def apply_scheduled():
    """Apply due scheduled publish/unpublish. Call from cron or job."""
    now = datetime.utcnow()
    due = db.session.query(CMSPublishSchedule).filter(CMSPublishSchedule.applied_at.is_(None), CMSPublishSchedule.scheduled_at <= now).all()
    applied = []
    for s in due:
        try:
            if s.entity_type == "catalog":
                c = session.query(CMSCatalog).filter_by(id=s.entity_id, is_head=True).first()
                if c:
                    if s.action == "publish":
                        c.status = "published"
                        c.live_version = c.version_id or 1
                    else:
                        c.status = "draft"
                    c.updated_at = now
            elif s.entity_type == "category":
                c = session.query(CMSCategory).filter_by(id=s.entity_id, is_head=True).first()
                if c:
                    if s.action == "publish":
                        c.status = "published"
                        c.live_version = c.version_id or 1
                    else:
                        c.status = "draft"
                    c.updated_at = now
            elif s.entity_type == "product":
                p = session.query(CMSProduct).filter_by(id=s.entity_id, is_head=True).first()
                if p:
                    if s.action == "publish":
                        p.status = "published"
                        p.live_version = p.version_id or 1
                    else:
                        p.status = "draft"
                    p.updated_at = now
            s.applied_at = now
            applied.append({"id": s.id, "entity_type": s.entity_type, "entity_id": s.entity_id, "action": s.action})
        except Exception:
            pass
    session.commit()
    return jsonify({"applied": len(applied), "items": applied}), 200
