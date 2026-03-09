from flasgger import Swagger
from flask import Flask

from app.logger.logs_router import logs_router
from app.dashboard.routes.console_setup_routes import console_setup_bp
from app.dashboard.routes.dashboard_router import dashboard_router
from app.routers.segments_router import segment_router
from app.routers.search_router import router as search_router
from app.variant.routes import variant_router


def create_app():
    app = Flask(__name__)
    Swagger(app)  # ✅ Enable Swagger UI
    app.register_blueprint(search_router, url_prefix='/api/v1/search/')
    app.register_blueprint(variant_router, url_prefix='/api/v1/variant')
    app.register_blueprint(logs_router, url_prefix='/api/v1/logger')
    app.register_blueprint(segment_router, url_prefix='/api/v1/segment')

    app.register_blueprint(console_setup_bp, url_prefix='/api/v1/console')
    app.register_blueprint(dashboard_router, url_prefix='/api/v1/dashboard')
    return app


app = create_app()
