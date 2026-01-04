"""
RoboTrader20Z - Gerenciador de Credenciais de Trading (Zero-Trust)
Responsável por criptografar, descriptografar e gerenciar o CRUD das chaves de API das corretoras.
Utiliza Fernet para criptografia simétrica.
"""

import os
import logging
from typing import List, Dict, Any, Optional
from cryptography.fernet import Fernet
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import UserAPIKey, ExchangeType, User
from database import get_db_session
from config import Config

logger = logging.getLogger(__name__)

class TradingCredentialsManager:
    """Gerenciador de Credenciais de Trading com foco em Zero-Trust."""
    
    def __init__(self, config: Config):
        self.config = config
        encryption_key = self.config.security.API_KEYS_ENCRYPTION_KEY
        
        if not encryption_key:
            logger.error("API_KEYS_ENCRYPTION_KEY não definida. As credenciais não serão criptografadas.")
            # Em um ambiente de produção real, isso deveria levantar um erro fatal.
            # Para fins de demonstração, usaremos uma chave de fallback (NÃO SEGURO PARA PROD).
            if self.config.ENVIRONMENT == 'production':
                 raise ValueError("API_KEYS_ENCRYPTION_KEY must be set in production environment.")
            self.fernet = Fernet(Fernet.generate_key()) # Chave temporária
            logger.warning("Usando chave de criptografia temporária. Configure API_KEYS_ENCRYPTION_KEY.")
        else:
            self.fernet = Fernet(encryption_key.encode('utf-8'))

    def _encrypt(self, data: str) -> str:
        """Criptografa dados usando Fernet."""
        if not data:
            return ""
        return self.fernet.encrypt(data.encode('utf-8')).decode('utf-8')

    def _decrypt(self, data: str) -> str:
        """Descriptografa dados usando Fernet."""
        if not data:
            return ""
        try:
            return self.fernet.decrypt(data.encode('utf-8')).decode('utf-8')
        except Exception as e:
            logger.error(f"Falha na descriptografia: {e}")
            return ""

    def add_credentials(self, user_id: str, exchange: str, api_key: str, secret_key: str, 
                        passphrase: Optional[str] = None, is_testnet: bool = True) -> Dict[str, Any]:
        """Adiciona novas credenciais de trading criptografadas."""
        
        encrypted_api_key = self._encrypt(api_key)
        encrypted_secret_key = self._encrypt(secret_key)
        encrypted_passphrase = self._encrypt(passphrase) if passphrase else None
        
        try:
            exchange_enum = ExchangeType(exchange.lower())
        except ValueError:
            raise ValueError(f"Exchange '{exchange}' não suportada.")

        with get_db_session() as session:
            # Verifica se já existe uma chave para o usuário/exchange/testnet
            existing_key = session.query(UserAPIKey).filter(
                UserAPIKey.user_id == user_id,
                UserAPIKey.exchange == exchange_enum,
                UserAPIKey.is_testnet == is_testnet
            ).first()

            if existing_key:
                # Atualiza credenciais existentes
                existing_key.api_key_encrypted = encrypted_api_key
                existing_key.secret_key_encrypted = encrypted_secret_key
                existing_key.passphrase_encrypted = encrypted_passphrase
                existing_key.updated_at = datetime.now(timezone.utc)
                session.add(existing_key)
                session.commit()
                logger.info("Credenciais de trading atualizadas com sucesso.", user_id=user_id, exchange=exchange)
                return self._format_key_response(existing_key, show_sensitive=False)
            else:
                # Cria novas credenciais
                new_key = UserAPIKey(
                    user_id=user_id,
                    exchange=exchange_enum,
                    api_key_encrypted=encrypted_api_key,
                    secret_key_encrypted=encrypted_secret_key,
                    passphrase_encrypted=encrypted_passphrase,
                    is_testnet=is_testnet
                )
                session.add(new_key)
                session.commit()
                logger.info("Novas credenciais de trading adicionadas com sucesso.", user_id=user_id, exchange=exchange)
                return self._format_key_response(new_key, show_sensitive=False)

    def get_credentials(self, user_id: str, exchange: str, is_testnet: bool = True) -> Optional[Dict[str, str]]:
        """
        Obtém credenciais descriptografadas.
        ATENÇÃO: Deve ser usado APENAS por módulos internos do backend (ex: engine de trading).
        O frontend NUNCA deve receber as chaves descriptografadas.
        """
        try:
            exchange_enum = ExchangeType(exchange.lower())
        except ValueError:
            raise ValueError(f"Exchange '{exchange}' não suportada.")

        with get_db_session() as session:
            key = session.query(UserAPIKey).filter(
                UserAPIKey.user_id == user_id,
                UserAPIKey.exchange == exchange_enum,
                UserAPIKey.is_testnet == is_testnet
            ).first()

            if key:
                return {
                    "api_key": self._decrypt(key.api_key_encrypted),
                    "secret_key": self._decrypt(key.secret_key_encrypted),
                    "passphrase": self._decrypt(key.passphrase_encrypted) if key.passphrase_encrypted else None,
                    "exchange": key.exchange.value,
                    "is_testnet": key.is_testnet
                }
            return None

    def list_credentials(self, user_id: str) -> List[Dict[str, Any]]:
        """Lista todas as credenciais de trading do usuário (sem as chaves secretas)."""
        with get_db_session() as session:
            keys = session.query(UserAPIKey).filter(UserAPIKey.user_id == user_id).all()
            return [self._format_key_response(key, show_sensitive=False) for key in keys]

    def delete_credentials(self, user_id: str, key_id: str) -> bool:
        """Deleta uma credencial de trading pelo ID."""
        with get_db_session() as session:
            key = session.query(UserAPIKey).filter(
                UserAPIKey.user_id == user_id,
                UserAPIKey.id == key_id
            ).first()
            
            if key:
                session.delete(key)
                session.commit()
                logger.info("Credencial de trading deletada.", user_id=user_id, key_id=key_id)
                return True
            return False

    def _format_key_response(self, key: UserAPIKey, show_sensitive: bool = False) -> Dict[str, Any]:
        """Formata a resposta da chave de API."""
        response = {
            "id": str(key.id),
            "exchange": key.exchange.value,
            "is_testnet": key.is_testnet,
            "is_active": key.is_active,
            "created_at": key.created_at.isoformat(),
            "updated_at": key.updated_at.isoformat() if key.updated_at else None,
            "last_used": key.last_used.isoformat() if key.last_used else None,
            "rate_limit_per_minute": key.rate_limit_per_minute,
            "permissions": key.permissions
        }
        
        if show_sensitive:
            response["api_key"] = self._decrypt(key.api_key_encrypted)
            response["secret_key"] = self._decrypt(key.secret_key_encrypted)
            response["passphrase"] = self._decrypt(key.passphrase_encrypted) if key.passphrase_encrypted else None
        else:
            # Zero-Trust: Retorna apenas os primeiros e últimos 4 caracteres da chave para identificação
            response["api_key_hint"] = f"{key.api_key_encrypted[:4]}...{key.api_key_encrypted[-4:]}"
            
        return response

# Variável global para o gerenciador de credenciais
_credentials_manager: Optional[TradingCredentialsManager] = None

def initialize_credentials_manager(config: Config) -> TradingCredentialsManager:
    """Inicializa o gerenciador de credenciais."""
    global _credentials_manager
    _credentials_manager = TradingCredentialsManager(config)
    logger.info("TradingCredentialsManager inicializado.")
    return _credentials_manager

def get_credentials_manager() -> TradingCredentialsManager:
    """Retorna a instância do gerenciador de credenciais."""
    if _credentials_manager is None:
        raise RuntimeError("TradingCredentialsManager não inicializado. Chame initialize_credentials_manager primeiro.")
    return _credentials_manager

