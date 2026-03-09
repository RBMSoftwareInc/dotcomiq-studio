import base64
import json
import logging
import pickle
import uuid
import re
from datetime import datetime, timedelta

from fido2.utils import websafe_encode
from flask import request, jsonify, Blueprint
from fido2.server import Fido2Server
from fido2.webauthn import PublicKeyCredentialRpEntity, PublicKeyCredentialUserEntity, AttestedCredentialData, \
    CollectedClientData, AttestationObject, AuthenticatorData
from fido2.cose import CoseKey
from base64 import b64encode as std_b64encode, b64decode, urlsafe_b64encode

from db.cms_models import CMSUser, CMSUserSession
from db.db_models import Session
from extensions import db

import cbor2

cms_auth_api_bp = Blueprint('cms_login_api', __name__)

logger = logging.getLogger(__name__)


@cms_auth_api_bp.route('/users', methods=['GET'])
def list_users():
    """List CMS users (id, name, email, role) for project members and dropdowns."""
    users = db_session.query(CMSUser).order_by(CMSUser.email).all()
    return jsonify([{"id": u.id, "name": u.name, "email": u.email, "role": u.role} for u in users])


@cms_auth_api_bp.route('/login', methods=['POST'])
def login_password():
    """Password login: body { email, password }. Returns user id, name, email, role for X-User-Id / X-User-Role."""
    data = request.get_json() or {}
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify({"error": "email and password required"}), 400
    user = db_session.query(CMSUser).filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Invalid email or password"}), 401
    try:
        if not user.check_password(password):
            return jsonify({"error": "Invalid email or password"}), 401
    except Exception:
        return jsonify({"error": "Invalid email or password"}), 401
    user.last_login = datetime.utcnow()
    db.session.commit()
    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
    }), 200
#logging.basicConfig(level=logging.DEBUG)

# Relying Party (RP) configuration
server = Fido2Server(
    PublicKeyCredentialRpEntity(name="comIQ Studio", id="localhost"),
    verify_origin=lambda origin: origin in ["http://localhost:3000", "https://localhost:3000"]
)

# Temporary in-memory store for WebAuthn state
webauthn_states = {}


# Clean up expired state entries (older than 1 hour)
def cleanup_expired_sessions():
    expiration_time = datetime.utcnow() - timedelta(hours=1)
    db_session.query(CMSUserSession).filter(CMSUserSession.created_at < expiration_time).delete()
    db_session.commit()


ALG_MAP = {
    "ES256": -7,
    "RS256": -257,
    "PS256": -37,
    "ES384": -35,
    "ES512": -36,
    "RS1": -65535
}


# Helper functions for base64 encoding/decoding
def b64encode(data):
    if not isinstance(data, bytes):
        logger.error(f"Expected bytes for b64encode, got {type(data)}: {data}")
        raise TypeError(f"Expected bytes, got {type(data)}: {data}")
    return base64.urlsafe_b64encode(data).decode('utf-8').rstrip('=')


def b64decodeo(data, field_name="data"):
    if isinstance(data, bytes):
        return data
    if not isinstance(data, str):
        logger.error(f"Expected string for {field_name}, got {type(data)}: {data}")
        raise ValueError(f"Expected string for {field_name}, got {type(data)}")

    # Check for empty or whitespace-only strings
    if not data or data.isspace():
        logger.error(f"Empty or whitespace-only string for {field_name}: '{data}'")
        raise ValueError(f"Empty or whitespace-only string for {field_name}")

    # Validate base64 string characters
    if not re.match(r'^[A-Za-z0-9\-_]+$', data):
        logger.error(f"Invalid base64 characters in {field_name}: '{data}'")
        raise ValueError(f"Invalid base64 characters in {field_name}")

    # Validate length before padding
    original_length = len(data)
    if original_length % 4 == 1:
        logger.error(f"Invalid base64 string for {field_name}: length {original_length} is not valid (mod 4 = 1)")
        raise ValueError(f"Invalid base64 string for {field_name}: length {original_length} is not valid")

    try:
        # Add padding and decode
        padded_data = data + ('=' * (4 - original_length % 4))
        logger.debug(f"Decoding {field_name}: original='{data}', padded='{padded_data}'")
        decoded = base64.urlsafe_b64decode(padded_data)
        logger.debug(f"Decoded {field_name} to {len(decoded)} bytes")
        return decoded
    except Exception as e:
        logger.error(f"Failed to decode {field_name}: {str(e)}, value: '{data}'")
        raise


db_session: Session = db.session


@cms_auth_api_bp.route('/register/options', methods=['POST'])
def register_options():
    def encode_obj(obj):
        if isinstance(obj, bytes):
            return websafe_encode(obj)
        elif isinstance(obj, list):
            return [encode_obj(i) for i in obj]
        elif isinstance(obj, dict):
            return {k: encode_obj(v) for k, v in obj.items()}
        elif hasattr(obj, 'value'):
            return obj.value
        elif hasattr(obj, '__dict__'):
            return encode_obj(vars(obj))
        elif hasattr(obj, '_asdict'):
            return encode_obj(obj._asdict())
        elif isinstance(obj, (str, int, float, bool)) or obj is None:
            return obj
        return str(obj)

    data = request.get_json()
    email = data.get('username')
    if not email:
        return jsonify({'message': 'Email is required.'}), 400

    user = db_session.query(CMSUser).filter_by(email=email).first()
    if not user:
        user = CMSUser(
            name=email.split('@')[0],
            email=email,
            role='user',
            password_hash=''
        )
        user.set_password('default_password')
        db_session.add(user)
        db_session.commit()

    user_entity = PublicKeyCredentialUserEntity(
        id=email.encode('utf-8'),
        name=email,
        display_name=email
    )

    options, state = server.register_begin(
        user=user_entity,
        user_verification="preferred",
        authenticator_attachment="platform"
    )

    state_id = str(uuid.uuid4())
    misc_info = {
        'ip_address': request.remote_addr,
        'user_agent': request.headers.get('User-Agent')
    }

    session_entry = CMSUserSession(
        state_id=state_id,
        user_id=user.id,
        state_data=pickle.dumps(state),
        misc_info=misc_info
    )
    db_session.add(session_entry)
    db_session.commit()

    cleanup_expired_sessions()

    response_dict = encode_obj(options)
    response_dict['state_id'] = state_id

    logger.info(f"Generated registration options for {email} with state_id {state_id}.")
    return jsonify(response_dict)


@cms_auth_api_bp.route('/register/verify', methods=['POST'])
def register_verify():
    data = request.get_json()
    logger.info(f"Received registration verification data: {json.dumps(data, indent=2)}")

    state_id = data.get('state_id')
    session_entry = db_session.query(CMSUserSession).filter_by(state_id=state_id).first()
    if not state_id or not session_entry:
        logger.error(f"Invalid or missing state ID: {state_id}")
        return jsonify({'message': 'Invalid or missing state ID.'}), 400

    try:
        state = pickle.loads(session_entry.state_data)
        logger.debug(f"Loaded state: {json.dumps(state, indent=2, default=str)}")
        user = session_entry.user
        email = user.email

        # Clean up session
        db_session.query(CMSUserSession).filter_by(state_id=state_id).delete()
        db_session.commit()

        # Validate required fields
        if not all(k in data for k in ['id', 'rawId', 'type', 'response']):
            logger.error("Missing required fields in request data")
            return jsonify({'message': 'Missing required fields'}), 400

        if 'clientDataJSON' not in data['response'] or 'attestationObject' not in data['response']:
            logger.error("Missing response subfields in request data")
            return jsonify({'message': 'Missing response subfields'}), 400

        if data['type'] != 'public-key':
            logger.error(f"Invalid credential type: {data['type']}")
            return jsonify({'message': 'Invalid credential type'}), 400

        client_data_bytes = b64decodeo(data['response']['clientDataJSON'])
        attestation_object_bytes = b64decodeo(data['response']['attestationObject'])

        client_data = CollectedClientData(client_data_bytes)
        attestation_object = AttestationObject(attestation_object_bytes)

        if client_data.type != 'webauthn.create':
            logger.error(f"Invalid client data type: {client_data.type}")
            return jsonify({'message': 'Invalid client data type'}), 400

        # Sanitize pub_key_cred_params for FIDO2 compliance
        if 'pub_key_cred_params' in state:
            sanitized = []
            for param in state['pub_key_cred_params']:
                alg = param.get('alg')
                if isinstance(alg, str):
                    alg_value = ALG_MAP.get(alg)
                    if alg_value is None:
                        logger.error(f"Unsupported algorithm string: {alg}")
                        return jsonify({'message': f"Unsupported algorithm: {alg}"}), 400
                    sanitized.append({"type": param.get("type", "public-key"), "alg": alg_value})
                elif isinstance(alg, int):
                    sanitized.append({"type": param.get("type", "public-key"), "alg": alg})
                else:
                    logger.error(f"Invalid algorithm format: {alg}")
                    return jsonify({'message': f"Invalid algorithm format: {alg}"}), 400
            state['pub_key_cred_params'] = sanitized
            logger.debug(f"Sanitized pub_key_cred_params: {sanitized}")

        logger.debug("Using global Fido2Server for registration verification")

        auth_data = server.register_complete(
            state=state,
            client_data=client_data,
            attestation_object=attestation_object
        )

        logger.debug(f"auth_data type: {type(auth_data)}")
        logger.debug(f"auth_data dir: {dir(auth_data)}")
        logger.debug(f"auth_data: {auth_data}")
        logger.debug(f"auth_data.credential_data: {auth_data.credential_data}")

        aaguid = bytes(auth_data.credential_data.aaguid)
        logger.debug(f"Extracted AAGUID: {aaguid.hex()}")

        public_key = auth_data.credential_data.public_key
        if isinstance(public_key, CoseKey):
            public_key_bytes = cbor2.dumps(public_key)
        else:
            logger.error(f"Unexpected public_key type: {type(public_key)}, value: {public_key}")
            return jsonify({'message': f"Unexpected public_key type: {type(public_key)}"}), 400

        # Log the credential ID in hex (same format as /login/verify)
        credential_id = auth_data.credential_data.credential_id
        logger.info(f"New credential registered (hex): {credential_id.hex()}")

        sign_count = getattr(auth_data, 'counter', 0)
        logger.debug(f"Retrieved sign_count (counter): {sign_count}")

        credential_data = {
            'credential_id': b64encode(credential_id),
            'public_key': b64encode(public_key_bytes),
            'aaguid': b64encode(aaguid),
            'sign_count': sign_count,
            'created_at': datetime.utcnow().isoformat()
        }

        # Log the stored credential_id in base64url format
        logger.debug(f"Stored credential_id (base64url): {credential_data['credential_id']}")

        # Log webauthn_credentials before and after update
        logger.debug(f"Before adding credential, webauthn_credentials: {user.webauthn_credentials}")
        user.add_webauthn_credential(credential_data)
        logger.debug(f"After adding credential, webauthn_credentials: {user.webauthn_credentials}")

        # Flush and commit the session
        try:
            db_session.flush()
            db_session.commit()
        except Exception as e:
            db_session.rollback()
            logger.error(f"Failed to commit session: {str(e)}")
            return jsonify({'message': f"Database commit failed: {str(e)}"}), 500

        # Re-fetch the user to confirm the database state
        user_refreshed = db_session.query(CMSUser).filter_by(email=email).first()
        if not user_refreshed:
            logger.error(f"User {email} not found after commit")
            return jsonify({'message': 'User not found after registration'}), 500
        logger.debug(f"After commit, webauthn_credentials in DB: {user_refreshed.webauthn_credentials}")

        # Verify the new credential is in the database
        if not any(cred['credential_id'] == credential_data['credential_id'] for cred in
                   user_refreshed.webauthn_credentials):
            logger.error(f"New credential not found in database after commit: {credential_data['credential_id']}")
            return jsonify({'message': 'Failed to save credential to database'}), 500

        logger.info(f"User {email} successfully registered a WebAuthn credential.")
        return jsonify({'message': 'Registered successfully!'})

    except Exception as e:
        logger.exception(f"Registration failed: {str(e)}")
        return jsonify({'message': f'Registration failed: {str(e)}'}), 400


@cms_auth_api_bp.route('/login/options', methods=['POST'])
def login_options():
    data = request.get_json()
    email = data.get('username')

    user = db_session.query(CMSUser).filter_by(email=email).first()
    if not user or not user.webauthn_credentials:
        logger.error(f"User {email} not found or not registered for biometric login")
        return jsonify({'message': 'User not registered for biometric login.'}), 400

    logger.debug(f"User {email} webauthn_credentials: {user.webauthn_credentials}")

    credentials = []
    for cred in user.webauthn_credentials:
        try:
            credential_id = b64decodeo(cred['credential_id'], "credential_id")
            public_key_bytes = b64decodeo(cred['public_key'], "public_key")
            aaguid_raw = cred.get('aaguid', b'\x00' * 16)
            aaguid = b64decodeo(aaguid_raw, "aaguid") if isinstance(aaguid_raw, str) else aaguid_raw

            public_key = cbor2.loads(public_key_bytes)
            cred_id_len = len(credential_id).to_bytes(2, byteorder='big')
            raw_data = aaguid + cred_id_len + credential_id + public_key_bytes
            credential = AttestedCredentialData(raw_data)
            credentials.append(credential)
        except Exception as e:
            logger.error(f"Failed to parse credential: {cred}, error: {str(e)}")
            continue

    if not credentials:
        logger.error("No valid credentials found after processing")
        return jsonify({'message': 'No valid credentials found for biometric login.'}), 400

    options, state = server.authenticate_begin(
        credentials=credentials,
        user_verification="preferred"
    )

    state_id = str(uuid.uuid4())
    if 'challenge' in state and isinstance(state['challenge'], str):
        try:
            state['challenge'] = b64decodeo(state['challenge'], "state challenge")
            logger.debug(f"Decoded state challenge to raw bytes (hex): {state['challenge'].hex()}")
        except Exception as e:
            logger.error(f"Failed to decode state challenge: {str(e)}")
            return jsonify({'message': 'Failed to decode challenge'}), 500

    webauthn_states[state_id] = state
    logger.debug(f"Stored state for state_id {state_id}: {state}")

    challenge = options.get('challenge', b'')
    if not isinstance(challenge, bytes):
        logger.error(f"Challenge is not bytes: {type(challenge)}, value: {challenge}")
        return jsonify({'message': 'Invalid challenge format'}), 500

    encoded_challenge = b64encode(challenge)

    options_dict = {
        'challenge': encoded_challenge,
        'allowCredentials': [
            {
                'type': cred.type.value,
                'id': b64encode(cred.credential_id)
            }
            for cred in options.get('allowCredentials', [])
        ],
        'timeout': int(options.get('timeout', 60000)),
        'userVerification': str(options.get('userVerification', 'preferred')),
        'state_id': state_id
    }

    logger.debug(f"Generated /login/options response: {options_dict}")
    return jsonify(options_dict)


@cms_auth_api_bp.route('/login/verify', methods=['POST'])
def login_verify():
    data = request.get_json()
    logger.debug(f"Received login verification data: {json.dumps(data, indent=2)}")

    state_id = data.get('state_id')
    if not state_id or state_id not in webauthn_states:
        logger.error(f"Invalid or missing state ID: {state_id}")
        return jsonify({'message': 'Invalid or missing state ID.'}), 400

    state = webauthn_states.pop(state_id)
    logger.debug(f"Retrieved state for state_id {state_id}: {state}")

    try:
        # Log raw values before any decoding attempts
        logger.debug(f"Raw rawId: '{data.get('rawId')}'")
        logger.debug(f"Raw response.authenticatorData: '{data['response'].get('authenticatorData')}'")
        logger.debug(f"Raw response.clientDataJSON: '{data['response'].get('clientDataJSON')}'")
        logger.debug(f"Raw response.signature: '{data['response'].get('signature')}'")
        logger.debug(f"Raw response.userHandle: '{data['response'].get('userHandle')}'")

        # Decode each field with specific error handling
        raw_id = b64decodeo(data['rawId'], "rawId")
        response_data = data['response']
        authenticator_data = b64decodeo(response_data['authenticatorData'], "authenticatorData")
        client_data_json = b64decodeo(response_data['clientDataJSON'], "clientDataJSON")
        signature = b64decodeo(response_data['signature'], "signature")
        user_handle = b64decodeo(response_data['userHandle'], "userHandle") if response_data.get('userHandle') else None

        credential = {
            'id': data['id'],
            'rawId': raw_id,
            'type': data['type'],
            'response': {
                'authenticatorData': authenticator_data,
                'clientDataJSON': client_data_json,
                'signature': signature,
                'userHandle': user_handle,
            }
        }

        logger.debug(f"Client rawId (hex): {credential['rawId'].hex()}")

        user = None
        for u in db_session.query(CMSUser).all():
            logger.debug(f"Checking user: {u.email}")
            for cred in u.webauthn_credentials:
                stored_credential_id = b64decodeo(cred['credential_id'], "stored credential_id")
                logger.debug(f"Stored credential_id (hex): {stored_credential_id.hex()}")
                if stored_credential_id == credential['rawId']:
                    user = u
                    logger.info(f"Found matching user: {u.email}")
                    break
            if user:
                break

        if not user:
            logger.error("No user found with matching credential ID")
            return jsonify({'message': 'Credential not recognized.'}), 400

        allowed_creds = []
        for c in user.webauthn_credentials:
            try:
                credential_id = b64decodeo(c['credential_id'], "credential_id")
                public_key_bytes = b64decodeo(c['public_key'], "public_key")
                aaguid_raw = c.get('aaguid', b'\x00' * 16)
                aaguid = b64decodeo(aaguid_raw, "aaguid") if isinstance(aaguid_raw, str) else aaguid_raw

                public_key = cbor2.loads(public_key_bytes)
                cred_id_len = len(credential_id).to_bytes(2, byteorder='big')
                raw_data = aaguid + cred_id_len + credential_id + public_key_bytes
                cred_obj = AttestedCredentialData(raw_data)
                logger.debug(f"Constructed credential ID (hex): {cred_obj.credential_id.hex()}")
                allowed_creds.append(cred_obj)
            except Exception as e:
                logger.error(f"Failed to construct AttestedCredentialData for credential: {c}, error: {str(e)}")
                continue

        if not allowed_creds:
            logger.error("No valid credentials available for authentication")
            return jsonify({'message': 'No valid credentials available for authentication.'}), 400

        matched_cred = next((c for c in allowed_creds if c.credential_id == credential['rawId']), None)
        if not matched_cred:
            logger.error("Credential ID from client does not match any allowed credentials")
            return jsonify({'message': 'Credential not recognized.'}), 400

        logger.info("Credential matched successfully, proceeding with verification")

        client_data = CollectedClientData(credential['response']['clientDataJSON'])
        logger.debug(f"Deserialized client_data: {client_data}, type: {client_data.type}")
        logger.debug(f"Client challenge (raw): {client_data.challenge}")
        if isinstance(client_data.challenge, bytes):
            logger.debug(f"Client challenge (hex): {client_data.challenge.hex()}")
        else:
            logger.error(
                f"Client challenge is not bytes: {type(client_data.challenge)}, value: {client_data.challenge}")

        auth_data = AuthenticatorData(credential['response']['authenticatorData'])
        logger.debug(f"Deserialized auth_data: {auth_data}")

        expected_challenge = state.get('challenge', b'')
        if not isinstance(expected_challenge, bytes):
            logger.error(f"Expected challenge is not bytes: {type(expected_challenge)}, value: {expected_challenge}")
            return jsonify({'message': 'Invalid challenge in state'}), 400
        logger.debug(f"Expected challenge (hex): {expected_challenge.hex()}")

        server.authenticate_complete(
            state=state,
            credentials=[matched_cred],
            credential_id=credential['rawId'],
            client_data=client_data,
            auth_data=auth_data,
            signature=credential['response']['signature']
        )

        user.last_login = datetime.utcnow()
        db.session.commit()

        logger.info(f"User {user.email} logged in successfully")
        return jsonify({'message': 'Logged in successfully!'})
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        return jsonify({'message': f'Login failed: {str(e)}'}), 400
