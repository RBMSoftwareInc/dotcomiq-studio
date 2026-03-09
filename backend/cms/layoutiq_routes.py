from flask import Flask, request, jsonify, Blueprint
from datetime import datetime

from sqlalchemy import func

from extensions import db, get_db
from db.cms_layout_models import PageType, DataWidget, Layout, Fragment, Store, layout_data_widget_association

cms_layout_api_bp = Blueprint('cms_layout_api_bp', __name__)

# Valid status values
VALID_STORE_STATUSES = ['Active', 'Inactive', 'Suspended']
VALID_LAYOUT_STATUSES = ['Published', 'Draft']
VALID_FRAGMENT_STATUSES = ['Active', 'Inactive']


# Helper function to handle errors
def handle_error(message, status_code):
    return jsonify({'error': message}), status_code


# Page Type Endpoints
@cms_layout_api_bp.route('/page_types', methods=['GET'])
def get_all_page_types():
    page_types = PageType.query.filter_by(is_active=True).all()  # Only return active page types
    return jsonify([page_type.to_dict() for page_type in page_types]), 200


@cms_layout_api_bp.route('/stores/list', methods=['GET'])
def get_stores():
    """
    Retrieve a list of all stores from the cms_stores table.
    Returns:
        JSON response with a list of stores or an error message.
    """
    try:
        # Fetch all stores from the database
        stores = Store.query.all()
        # Convert stores to a JSON-serializable format
        stores_data = [store.to_dict() for store in stores]
        return jsonify({"stores": stores_data}), 200
    except Exception as e:
        return jsonify({"error": "Failed to retrieve stores", "message": str(e)}), 500


# Data Widget Endpoints
@cms_layout_api_bp.route('/data_widgets', methods=['GET'])
def get_all_data_widgets():
    try:
        page_type = request.args.get('page_type')
        layout_id = request.args.get('layout_id', type=int)
        allowed_widgets = request.args.getlist('allowed_widgets')

        query = DataWidget.query.filter_by(is_active=True)

        if page_type:
            query = query.filter(func.lower(DataWidget.page_types).contains(page_type.lower()))
        if layout_id:
            query = query.join(layout_data_widget_association).filter(layout_data_widget_association.c.layout_id == layout_id)
        if allowed_widgets:
            query = query.filter(DataWidget.type.in_(allowed_widgets))

        widgets = query.all()
        if not widgets:
            print(f"No widgets found for page_type={page_type}, layout_id={layout_id}, allowed_widgets={allowed_widgets}")
        return jsonify([widget.to_dict() for widget in widgets]), 200
    except Exception as e:
        print(f"Error fetching data widgets: {str(e)}")
        return jsonify({"error": "Failed to retrieve data widgets", "message": str(e)}), 500


@cms_layout_api_bp.route('/get/<int:layout_id>/fragments', methods=['GET'])
def get_fragments_by_layout_alt(layout_id):
    global fragments
    try:
        layout = Layout.query.get_or_404(layout_id)

        if layout:
            fragments = Fragment.query.filter_by(layout_id=layout.id).all()
            if not fragments:
                return jsonify({"message": f"No fragments found for layout_id={layout_id}"}), 200
        return jsonify([fragment.to_dict() for fragment in fragments]), 200
    except Exception as e:
        return jsonify({"error": "Failed to retrieve fragments for layout", "message": str(e)}), 500


@cms_layout_api_bp.route('/data_widgets/<uuid:widget_id>', methods=['GET'])
def get_data_widget(widget_id):
    widget = DataWidget.query.get_or_404(widget_id)
    return jsonify(widget.to_dict()), 200


# Layout Endpoints
@cms_layout_api_bp.route('/layouts', methods=['POST'])
def create_layout():
    data = request.get_json()
    required_fields = ['store_id', 'page_type_id', 'name', 'designer_id', 'structure', 'design_tone', 'store_type',
                       'category']
    if not data or any(field not in data for field in required_fields):
        return handle_error('Missing required fields', 400)

    # Validate store_id and page_type_id
    store = Store.query.get(data['store_id'])
    if not store:
        return handle_error('Invalid store_id', 400)
    page_type = PageType.query.get(data['page_type_id'])
    if not page_type:
        return handle_error('Invalid page_type_id', 400)

    # Validate status
    status = data.get('status', 'Published')
    if status not in VALID_LAYOUT_STATUSES:
        return handle_error(f"Invalid status. Must be one of {VALID_LAYOUT_STATUSES}", 400)

    layout = Layout(
        store_id=data['store_id'],
        page_type_id=data['page_type_id'],
        name=data['name'],
        is_custom=data.get('is_custom', False),
        designer_id=data['designer_id'],
        structure=data['structure'],
        design_tone=data['design_tone'],
        store_type=data['store_type'],
        category=data['category'],
        version=data.get('version', 1),
        status=status
    )
    db.session.add(layout)

    # Create fragments if provided
    if 'fragments' in data:
        for frag_data in data['fragments']:
            if 'name' not in frag_data:
                return handle_error('Fragment missing required field: name', 400)
            frag_status = frag_data.get('status', 'Active')
            if frag_status not in VALID_FRAGMENT_STATUSES:
                return handle_error(f"Invalid fragment status. Must be one of {VALID_FRAGMENT_STATUSES}", 400)
            fragment = Fragment(
                layout=layout,  # Set layout directly
                parent_id=frag_data.get('parent_id'),
                name=frag_data['name'],
                style=frag_data.get('style', {"background": "#FFFFFF", "padding": "16px"}),
                widget_id=frag_data.get('widget_id'),
                order_num=frag_data.get('order_num', 0),
                version=frag_data.get('version', 1),
                status=frag_status,
                is_user_defined=frag_data.get('is_user_defined', False)
            )
            db.session.add(fragment)

    db.session.commit()
    return jsonify(layout.to_dict()), 201


@cms_layout_api_bp.route('/layouts/<uuid:layout_id>', methods=['GET'])
def get_layout(layout_id):
    layout = Layout.query.get_or_404(layout_id)
    return jsonify(layout.to_dict()), 200


@cms_layout_api_bp.route('/layouts/store/<int:store_id>', methods=['GET'])
def get_layouts_by_store(store_id):
    sort_by = request.args.get('sort_by', 'created_at')  # Options: 'created_at', 'name'
    sort_order = request.args.get('sort_order', 'asc')  # Options: 'asc', 'desc'
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    query = Layout.query.filter_by(store_id=store_id)
    if sort_by == 'name':
        query = query.order_by(Layout.name.asc() if sort_order == 'asc' else Layout.name.desc())
    else:
        query = query.order_by(Layout.created_at.asc() if sort_order == 'asc' else Layout.created_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    layouts = pagination.items
    return jsonify({
        'layouts': [layout.to_dict() for layout in layouts],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200


@cms_layout_api_bp.route('/layouts/<uuid:layout_id>', methods=['PUT'])
def update_layout(layout_id):
    layout = Layout.query.get_or_404(layout_id)
    data = request.get_json()

    # Validate store_id and page_type_id if provided
    if 'store_id' in data:
        store = Store.query.get(data['store_id'])
        if not store:
            return handle_error('Invalid store_id', 400)
        layout.store_id = data['store_id']
    if 'page_type_id' in data:
        page_type = PageType.query.get(data['page_type_id'])
        if not page_type:
            return handle_error('Invalid page_type_id', 400)
        layout.page_type_id = data['page_type_id']

    # Update layout fields
    layout.name = data.get('name', layout.name)
    layout.is_custom = data.get('is_custom', layout.is_custom)
    layout.designer_id = data.get('designer_id', layout.designer_id)
    layout.structure = data.get('structure', layout.structure)
    layout.design_tone = data.get('design_tone', layout.design_tone)
    layout.store_type = data.get('store_type', layout.store_type)
    layout.category = data.get('category', layout.category)
    layout.version = data.get('version', layout.version)
    if 'status' in data:
        if data['status'] not in VALID_LAYOUT_STATUSES:
            return handle_error(f"Invalid status. Must be one of {VALID_LAYOUT_STATUSES}", 400)
        layout.status = data['status']
    layout.updated_at = datetime.utcnow()

    # Update fragments if provided
    if 'fragments' in data:
        Fragment.query.filter_by(layout_id=layout_id).delete()
        for frag_data in data['fragments']:
            if 'name' not in frag_data:
                return handle_error('Fragment missing required field: name', 400)
            frag_status = frag_data.get('status', 'Active')
            if frag_status not in VALID_FRAGMENT_STATUSES:
                return handle_error(f"Invalid fragment status. Must be one of {VALID_FRAGMENT_STATUSES}", 400)
            fragment = Fragment(
                layout_id=layout.id,
                parent_id=frag_data.get('parent_id'),
                name=frag_data['name'],
                style=frag_data.get('style', {"background": "#FFFFFF", "padding": "16px"}),
                widget_id=frag_data.get('widget_id'),
                order_num=frag_data.get('order_num', 0),
                version=frag_data.get('version', 1),
                status=frag_status,
                is_user_defined=frag_data.get('is_user_defined', False)
            )
            db.session.add(fragment)

    db.session.commit()
    return jsonify(layout.to_dict()), 200


@cms_layout_api_bp.route('/layouts/<uuid:layout_id>', methods=['DELETE'])
def delete_layout(layout_id):
    layout = Layout.query.get_or_404(layout_id)
    db.session.delete(layout)
    db.session.commit()
    return jsonify({'message': 'Layout deleted'}), 200


# Fragment Endpoints
@cms_layout_api_bp.route('/fragments', methods=['POST'])
def create_fragment():
    data = request.get_json()
    required_fields = ['layout_id', 'name']
    if not data or any(field not in data for field in required_fields):
        return handle_error('Missing required fields', 400)

    # Validate layout_id
    layout = Layout.query.get(data['layout_id'])
    if not layout:
        return handle_error('Invalid layout_id', 400)

    # Validate status
    status = data.get('status', 'Active')
    if status not in VALID_FRAGMENT_STATUSES:
        return handle_error(f"Invalid status. Must be one of {VALID_FRAGMENT_STATUSES}", 400)

    fragment = Fragment(
        layout_id=data['layout_id'],
        parent_id=data.get('parent_id'),
        name=data['name'],
        style=data.get('style', {"background": "#FFFFFF", "padding": "16px"}),
        widget_id=data.get('widget_id'),
        order_num=data.get('order_num', 0),
        version=data.get('version', 1),
        status=status,
        is_user_defined=data.get('is_user_defined', False)
    )
    db.session.add(fragment)
    db.session.commit()
    return jsonify(fragment.to_dict()), 201


@cms_layout_api_bp.route('/fragments/<uuid:fragment_id>', methods=['GET'])
def get_fragment(fragment_id):
    fragment = Fragment.query.get_or_404(fragment_id)
    return jsonify(fragment.to_dict()), 200


@cms_layout_api_bp.route('/fragments/<uuid:fragment_id>', methods=['PUT'])
def update_fragment(fragment_id):
    fragment = Fragment.query.get_or_404(fragment_id)
    data = request.get_json()
    fragment.name = data.get('name', fragment.name)
    fragment.style = data.get('style', fragment.style)
    fragment.widget_id = data.get('widget_id', fragment.widget_id)
    fragment.order_num = data.get('order_num', fragment.order_num)
    fragment.version = data.get('version', fragment.version)
    if 'status' in data:
        if data['status'] not in VALID_FRAGMENT_STATUSES:
            return handle_error(f"Invalid status. Must be one of {VALID_FRAGMENT_STATUSES}", 400)
        fragment.status = data['status']
    fragment.is_user_defined = data.get('is_user_defined', fragment.is_user_defined)
    fragment.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(fragment.to_dict()), 200


@cms_layout_api_bp.route('/fragments/<uuid:fragment_id>', methods=['DELETE'])
def delete_fragment(fragment_id):
    fragment = Fragment.query.get_or_404(fragment_id)
    db.session.delete(fragment)
    db.session.commit()
    return jsonify({'message': 'Fragment deleted'}), 200


@cms_layout_api_bp.route('/layout-by-page-type', methods=['GET'])
def get_layouts_by_page_type():
    page_type = request.args.get('pageType')

    if not page_type:
        return jsonify({"error": "pageType query parameter is required"}), 400

    try:
        # Fetch the PageType
        page_type_record = PageType.query.filter_by(type=page_type, is_active=True).first()
        if not page_type_record:
            return jsonify({"error": f"Page type '{page_type}' not found or inactive"}), 404

        # Fetch layouts with their fragments and widgets
        layouts = page_type_record.layouts.all()

        # Format the response
        response = {
            "layouts": [
                {
                    "id": layout.id,
                    "storeId": layout.store_id,
                    "name": layout.name,
                    "structure": layout.structure,
                    "icon": layout.icon,
                    "tones": layout.tones,
                    "storeTypes": layout.store_types,
                    "pageTypeIds": [pt.id for pt in layout.page_types],
                    "isCustom": layout.is_custom,
                    "fragments": [
                        {
                            "id": fragment.id,
                            "name": fragment.name,
                            "style": fragment.style,
                            "widget": fragment.widget.to_dict() if fragment.widget else None,
                            "orderNum": fragment.order_num,
                        }
                        for fragment in layout.fragments.order_by(Fragment.order_num).all()
                    ]
                }
                for layout in layouts
            ]
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
