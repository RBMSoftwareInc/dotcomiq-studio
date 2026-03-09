"""
Flask application factory for dotComIQ Studio backend.
Registers blueprints and Swagger UI at /apidocs.
"""
from flask import Flask
from flask_cors import CORS

try:
    from flasgger import Swagger
    HAS_FLASGGER = True
except ImportError:
    HAS_FLASGGER = False

try:
    from flask_migrate import Migrate
    HAS_MIGRATE = True
except ImportError:
    HAS_MIGRATE = False
    Migrate = None

from cms.cms_auth import cms_auth_api_bp
from cms.cms_routes import cms_api_bp
from cms.layoutiq_routes import cms_layout_api_bp
from cms.project_routes import cms_project_bp
from cms.storefront_config_routes import cms_sf_config_bp
from config import Config
from extensions import db, cache
from routes.dynamic_pricing import dynamic_price_bp
from routes.health import health_bp
from routes.order_place_routes import order_placement_bp
from routes.smart_search import smart_search_bp
from routes.setup_config import setup_bp

# Swagger/OpenAPI template for inline API documentation
SWAGGER_TEMPLATE = {
    "swagger": "2.0",
    "info": {
        "title": "dotComIQ Studio API",
        "description": "CMS catalog, projects, lifecycle (lock/unlock, publish), layout and storefront APIs.",
        "version": "1.0.0",
    },
    "basePath": "/",
    "schemes": ["http", "https"],
    "tags": [
        {"name": "CMS Catalog", "description": "Catalogs, categories, products, SKUs CRUD and publish/unpublish"},
        {"name": "CMS Projects", "description": "Project lifecycle: assets, lock/unlock, publish"},
        {"name": "CMS Layout", "description": "Stores and layouts"},
    ],
    "consumes": ["application/json"],
    "produces": ["application/json"],
}


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}}, supports_credentials=True)

    db.init_app(app)
    cache.init_app(app)
    if HAS_MIGRATE and Migrate is not None:
        Migrate(app, db)

    # Register Blueprints
    app.register_blueprint(health_bp)  # /health, /ready (no prefix)
    app.register_blueprint(setup_bp, url_prefix='/api/v1/setup')
    app.register_blueprint(dynamic_price_bp, url_prefix='/api/v1/dynamic-price')
    app.register_blueprint(smart_search_bp, url_prefix='/api/v1/smart-search')
    app.register_blueprint(order_placement_bp, url_prefix='/api/v1/order')
    app.register_blueprint(cms_api_bp, url_prefix='/api/v1/cms')
    app.register_blueprint(cms_project_bp, url_prefix='/api/v1/cms/projects')
    app.register_blueprint(cms_auth_api_bp, url_prefix='/api/v1/cms/auth')
    app.register_blueprint(cms_sf_config_bp, url_prefix='/api/v1/cms/storefront/config')
    app.register_blueprint(cms_layout_api_bp, url_prefix='/api/v1/cms/layout')

    # Swagger UI: available at /apidocs when flasgger is installed
    if HAS_FLASGGER:
        Swagger(app, template=SWAGGER_TEMPLATE)

    # Session (SECRET_KEY from config / env)
    app.config['SECRET_KEY'] = app.config.get('SECRET_KEY', 'dev-secret')
    app.config['SESSION_COOKIE_SAMESITE'] = 'None'
    app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
    app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour

    from flask_debugtoolbar import DebugToolbarExtension
    app.config['DEBUG_TB_INTERCEPT_REDIRECTS'] = False
    toolbar = DebugToolbarExtension(app)

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
