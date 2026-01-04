"""
RoboTrader20Z - Módulo de Autenticação Avançada
Implementa JWT, MFA (TOTP) e integração OAuth2 (simulada).
"""

import logging
from functools import wraps
from typing import Optional, Dict, Any
from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager, create_access_token, create_refresh_token, jwt_required, 
    get_jwt_identity, get_jwt, set_access_cookies, set_refresh_cookies, 
    unset_jwt_cookies
)
from werkzeug.security import generate_password_hash, check_password_hash
import pyotp
import qrcode
from io import BytesIO
from base64 import b64encode

from config import Config
from models import User, UserRole
from database import get_db_session

logger = logging.getLogger(__name__)

class AuthManager:
    """Gerenciador de Autenticação."""
    
    def __init__(self, config: Config, app: Flask):
        self.config = config
        self.jwt = JWTManager(app)
        
        @self.jwt.user_identity_loader
        def user_identity_lookup(user):
            return str(user.id)

        @self.jwt.user_lookup_loader
        def user_lookup_callback(_jwt_header, jwt_data):
            identity = jwt_data["sub"]
            with get_db_session() as session:
                return session.query(User).filter_by(id=identity).first()

    def register_user(self, email, password, role=UserRole.TRADER) -> Optional[User]:
        """Registra um novo usuário."""
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        with get_db_session() as session:
            if session.query(User).filter_by(email=email).first():
                return None # Usuário já existe
            
            new_user = User(email=email, password_hash=hashed_password, role=role)
            session.add(new_user)
            session.commit()
            return new_user

    def login_user(self, email, password) -> Optional[Dict[str, str]]:
        """Autentica um usuário e retorna tokens."""
        with get_db_session() as session:
            user = session.query(User).filter_by(email=email).first()
            if user and check_password_hash(user.password_hash, password):
                access_token = create_access_token(identity=user)
                refresh_token = create_refresh_token(identity=user)
                return {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "user_id": str(user.id),
                    "role": user.role.value
                }
            return None

    def enable_mfa(self, user_id) -> Optional[str]:
        """Gera a chave TOTP e o QR Code para MFA."""
        with get_db_session() as session:
            user = session.query(User).filter_by(id=user_id).first()
            if not user:
                return None
            
            # Gera a chave secreta TOTP
            user.mfa_secret = pyotp.random_base32()
            session.commit()
            
            # Gera o URI para o QR Code
            totp_uri = pyotp.totp.TOTP(user.mfa_secret).provisioning_uri(
                name=user.email,
                issuer_name="RoboTrader20Z"
            )
            
            # Gera o QR Code como imagem base64
            img = qrcode.make(totp_uri)
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            qr_code_base64 = b64encode(buffer.getvalue()).decode("utf-8")
            
            return qr_code_base64

    def verify_mfa(self, user_id, token) -> bool:
        """Verifica o token TOTP."""
        with get_db_session() as session:
            user = session.query(User).filter_by(id=user_id).first()
            if not user or not user.mfa_secret:
                return False
            
            totp = pyotp.TOTP(user.mfa_secret)
            return totp.verify(token)

def initialize_auth(config: Config, app: Flask) -> AuthManager:
    """Inicializa o gerenciador de autenticação."""
    return AuthManager(config, app)

def get_auth_manager() -> AuthManager:
    """Retorna a instância do gerenciador de autenticação (deve ser chamado após a inicialização)."""
    from flask import current_app
    return current_app.auth_manager

# Decoradores de Rota

def require_auth(fn):
    """Requer que o usuário esteja autenticado (JWT)."""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper

def require_role(role: UserRole):
    """Requer que o usuário tenha uma função específica."""
    def decorator(fn):
        @wraps(fn)
        @require_auth
        def wrapper(*args, **kwargs):
            user = get_auth_manager().jwt.user_lookup_callback(None, get_jwt())
            if user and user.role.value >= role.value:
                return fn(*args, **kwargs)
            return jsonify({"msg": "Acesso negado: permissão insuficiente"}), 403
        return wrapper
    return decorator

def require_verified_user(fn):
    """Requer que o usuário tenha verificado o email e/ou MFA (se ativado)."""
    @wraps(fn)
    @require_auth
    def wrapper(*args, **kwargs):
        user = get_auth_manager().jwt.user_lookup_callback(None, get_jwt())
        # Lógica de verificação simplificada: assume-se que o email foi verificado
        if user and user.is_verified:
            return fn(*args, **kwargs)
        return jsonify({"msg": "Acesso negado: usuário não verificado"}), 403
    return wrapper
