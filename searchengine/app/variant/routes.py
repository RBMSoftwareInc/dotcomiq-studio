# File: app/variant/routes.py
from flask import Blueprint, request, jsonify

from flasgger import swag_from

from app.variant import variant_service

variant_router = Blueprint('variant_router', __name__)


@variant_router.route('/variants/detect', methods=['POST'])
@swag_from({
    'tags': ['Variants'],
    'description': 'Auto-detect and assign variants to products based on attributes',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'catalog_id': {'type': 'integer'},
                    'store_id': {'type': 'string'}
                },
                'required': ['catalog_id', 'store_id']
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Detection results',
            'schema': {
                'type': 'object',
                'properties': {
                    'status': {'type': 'string'},
                    'grouped_variants': {'type': 'array'}
                }
            }
        }
    }
})
def detect_variants():
    payload = request.get_json()
    return jsonify(variant_service.detect_variants(payload))


@variant_router.route('/variants/<int:group_id>', methods=['GET'])
def get_variant_group(group_id):
    return jsonify(variant_service.get_variant_group(group_id))


@variant_router.route('/variants', methods=['GET'])
def list_variant_groups():
    return jsonify(variant_service.list_variant_groups())
