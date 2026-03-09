from flask import Blueprint, jsonify, request
from flask_socketio import SocketIO, emit
import time

ingestion_router = Blueprint("ingestion_router", __name__, url_prefix="/api/v1/ingestion")
socketio = SocketIO()

@ingestion_router.route("/config", methods=["POST"])
def save_ingestion_config():
    data = request.get_json()
    return jsonify({"status": "success"})

@ingestion_router.route("/transform", methods=["POST"])
def save_transform_config():
    data = request.get_json()
    return jsonify({"status": "success"})

@ingestion_router.route("/validate", methods=["POST"])
def save_validate_config():
    data = request.get_json()
    return jsonify({"status": "success"})

@ingestion_router.route("/index", methods=["POST"])
def save_index_config():
    data = request.get_json()
    return jsonify({"status": "success"})

@ingestion_router.route("/start", methods=["POST"])
def start_ingestion():
    socketio.emit('ingestion_log', {'log': 'Ingestion started.'}, namespace='/ingestion')
    for i in range(3):
        time.sleep(1)
        socketio.emit('ingestion_log', {'log': f'Processing batch {i+1}...'}, namespace='/ingestion')
    socketio.emit('ingestion_status', {'status': 'Completed'}, namespace='/ingestion')
    return jsonify({"status": "success"})

@socketio.on('connect', namespace='/ingestion')
def handle_connect():
    emit('ingestion_log', {'log': 'Connected to ingestion WebSocket.'})

def init_socketio(app):
    socketio.init_app(app, cors_allowed_origins="*")
    return socketio