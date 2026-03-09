from flask import Blueprint, jsonify, request

from sqlalchemy.exc import SQLAlchemyError

from db.cms_catalog_models import CMSCatalog
from db.cms_layout_models import Store, StorefrontConfig, store_catalogs
from extensions import db

cms_sf_config_bp = Blueprint('cms_sf_config_bp', __name__)


# Dummy price calculation for preview (simplified for demo)
def calculate_preview_price(theme):
    base_price = 100
    if theme.get('primaryColor', '#1D4ED8') != '#1D4ED8':
        base_price += 10
    if theme.get('font', 'Roboto') != 'Roboto':
        base_price += 5
    return base_price


@cms_sf_config_bp.route('/theme', methods=['POST'])
def update_theme():
    try:
        data = request.get_json()
        theme = data.get('theme')
        if not theme:
            return jsonify({'error': 'Theme data is required'}), 400

        # For simplicity, assume store_id 1 (you can modify this based on authentication)
        store = Store.query.get(1)
        if not store:
            return jsonify({'error': 'Store not found'}), 404

        config = StorefrontConfig.query.filter_by(store_id=store.id).first()
        if config:
            config.theme = theme
        else:
            config = StorefrontConfig(
                store_id=store.id,
                theme=theme,
                layout_config={},
                cart_config={},
                checkout_config={},
                seo_config={},
                catalog_config={},
                profile_config={},
                misc_config={}
            )
            db.session.add(config)

        db.session.commit()
        preview_price = calculate_preview_price(theme)
        return jsonify({'previewPrice': preview_price}), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@cms_sf_config_bp.route('/save', methods=['POST'])
def save_config():
    try:
        data = request.get_json()
        store_id = 1  # For simplicity, assume store_id 1 (modify based on auth)
        store = Store.query.get(store_id)
        if not store:
            return jsonify({'error': 'Store not found'}), 404

        config_data = {
            'theme': data.get('theme', {}),
            'layout_config': data.get('layoutConfig', {}),
            'cart_config': data.get('cartConfig', {}),
            'checkout_config': data.get('checkoutConfig', {}),
            'seo_config': data.get('seoConfig', {}),
            'catalog_config': data.get('catalogConfig', {}),
            'profile_config': data.get('profileConfig', {}),
            'misc_config': data.get('miscConfig', {})
        }

        selected_catalogs = data.get('catalogs', [])

        config = StorefrontConfig.query.filter_by(store_id=store_id).first()
        if config:
            for key, value in config_data.items():
                setattr(config, key, value)
        else:
            config = StorefrontConfig(store_id=store_id, **config_data)
            db.session.add(config)

        # Update selected catalogs
        # First, clear existing catalog associations
        db.session.execute(store_catalogs.delete().where(store_catalogs.c.store_id == store_id))
        # Add new catalog associations
        for catalog_id in selected_catalogs:
            catalog = CMSCatalog.query.get(catalog_id)
            if catalog:
                db.session.execute(store_catalogs.insert().values(store_id=store_id, catalog_id=catalog_id))

        db.session.commit()
        return jsonify({'message': 'Configuration saved successfully'}), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@cms_sf_config_bp.route('/layout', methods=['POST'])
def save_layout():
    try:
        data = request.get_json()
        layout_config = data.get('layoutConfig')
        if not layout_config:
            return jsonify({'error': 'Layout configuration is required'}), 400

        store_id = 1  # For simplicity, assume store_id 1 (modify based on auth)
        store = Store.query.get(store_id)
        if not store:
            return jsonify({'error': 'Store not found'}), 404

        config = StorefrontConfig.query.filter_by(store_id=store_id).first()
        if config:
            config.layout_config = layout_config
        else:
            config = StorefrontConfig(
                store_id=store_id,
                theme={},
                layout_config=layout_config,
                cart_config={},
                checkout_config={},
                seo_config={},
                catalog_config={},
                profile_config={},
                misc_config={}
            )
            db.session.add(config)

        db.session.commit()
        return jsonify({'message': 'Layout saved successfully'}), 200
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
