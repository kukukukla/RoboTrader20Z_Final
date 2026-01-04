"""
RoboTrader20Z - Configuração Avançada do Sistema
Configurações robustas para produção com PostgreSQL, Redis, InfluxDB e segurança avançada
"""

import os
from datetime import timedelta
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from environs import Env

# Inicializar parser de variáveis de ambiente
env = Env()
env.read_env()

@dataclass
class DatabaseConfig:
    """Configurações avançadas do PostgreSQL"""
    # PostgreSQL Principal
    POSTGRES_HOST: str = env.str("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = env.int("POSTGRES_PORT", 5432)
    POSTGRES_DB: str = env.str("POSTGRES_DB", "robotrader_prod")
    POSTGRES_USER: str = env.str("POSTGRES_USER", "robotrader")
    POSTGRES_PASSWORD: str = env.str("POSTGRES_PASSWORD", "")
    
    # Connection Pooling
    SQLALCHEMY_POOL_SIZE: int = env.int("SQLALCHEMY_POOL_SIZE", 20)
    SQLALCHEMY_MAX_OVERFLOW: int = env.int("SQLALCHEMY_MAX_OVERFLOW", 30)
    SQLALCHEMY_POOL_TIMEOUT: int = env.int("SQLALCHEMY_POOL_TIMEOUT", 30)
    SQLALCHEMY_POOL_RECYCLE: int = env.int("SQLALCHEMY_POOL_RECYCLE", 3600)
    SQLALCHEMY_POOL_PRE_PING: bool = env.bool("SQLALCHEMY_POOL_PRE_PING", True)
    
    # Read Replica (para consultas de leitura)
    POSTGRES_READ_HOST: str = env.str("POSTGRES_READ_HOST", "localhost")
    POSTGRES_READ_PORT: int = env.int("POSTGRES_READ_PORT", 5433)
    
    @property
    def database_url(self) -> str:
        """URL de conexão principal do PostgreSQL"""
        return (f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
                f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}")
    
    @property
    def read_database_url(self) -> str:
        """URL de conexão para read replica"""
        return (f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
                f"@{self.POSTGRES_READ_HOST}:{self.POSTGRES_READ_PORT}/{self.POSTGRES_DB}")

@dataclass
class RedisConfig:
    """Configurações do Redis para cache e sessões"""
    REDIS_HOST: str = env.str("REDIS_HOST", "localhost")
    REDIS_PORT: int = env.int("REDIS_PORT", 6379)
    REDIS_DB: int = env.int("REDIS_DB", 0)
    REDIS_PASSWORD: str = env.str("REDIS_PASSWORD", "")
    REDIS_SSL: bool = env.bool("REDIS_SSL", False)
    
    # Configurações de cache
    CACHE_DEFAULT_TIMEOUT: int = env.int("CACHE_DEFAULT_TIMEOUT", 300)
    CACHE_KEY_PREFIX: str = env.str("CACHE_KEY_PREFIX", "robotrader:")
    
    @property
    def redis_url(self) -> str:
        """URL de conexão do Redis"""
        protocol = "rediss" if self.REDIS_SSL else "redis"
        auth = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"{protocol}://{auth}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

@dataclass
class InfluxDBConfig:
    """Configurações do InfluxDB para dados de time series"""
    INFLUX_URL: str = env.str("INFLUX_URL", "http://localhost:8086")
    INFLUX_TOKEN: str = env.str("INFLUX_TOKEN", "")
    INFLUX_ORG: str = env.str("INFLUX_ORG", "robotrader")
    INFLUX_BUCKET: str = env.str("INFLUX_BUCKET", "market_data")
    INFLUX_BUCKET_TRADES: str = env.str("INFLUX_BUCKET_TRADES", "trades")
    INFLUX_BUCKET_METRICS: str = env.str("INFLUX_BUCKET_METRICS", "metrics")

@dataclass
class SecurityConfig:
    

    """Configurações avançadas de segurança"""
    # JWT Configuration
    JWT_SECRET_KEY: str = env.str("JWT_SECRET_KEY", "")
    JWT_ACCESS_TOKEN_EXPIRES: timedelta = timedelta(hours=env.int("JWT_ACCESS_HOURS", 1))
    JWT_REFRESH_TOKEN_EXPIRES: timedelta = timedelta(days=env.int("JWT_REFRESH_DAYS", 30))
    JWT_ALGORITHM: str = env.str("JWT_ALGORITHM", "HS256")
    
    # Encryption
    ENCRYPTION_KEY: str = env.str("ENCRYPTION_KEY", "")
    FERNET_KEY: str = env.str("FERNET_KEY", "")
    
    # Rate Limiting
    RATELIMIT_STORAGE_URL: str = env.str("RATELIMIT_STORAGE_URL", "redis://localhost:6379/1")
    RATELIMIT_DEFAULT: str = env.str("RATELIMIT_DEFAULT", "1000 per hour")
    RATELIMIT_LOGIN: str = env.str("RATELIMIT_LOGIN", "5 per minute")
    RATELIMIT_API: str = env.str("RATELIMIT_API", "100 per minute")
    
    # CORS
    CORS_ORIGINS: list = field(default_factory=lambda: env.list("CORS_ORIGINS", ["http://localhost:3000", "https://robotrader.com"], subcast=str))
    
    # API Keys Encryption
    API_KEYS_ENCRYPTION_KEY: str = env.str("API_KEYS_ENCRYPTION_KEY", "")

@dataclass
class TradingConfig:
    """Configurações de trading e APIs de corretoras"""
    # Configurações gerais
    DEFAULT_POSITION_SIZE: float = env.float("DEFAULT_POSITION_SIZE", 0.02)  # 2% do portfolio
    MAX_POSITION_SIZE: float = env.float("MAX_POSITION_SIZE", 0.10)  # 10% máximo
    MAX_DAILY_TRADES: int = env.int("MAX_DAILY_TRADES", 50)
    
    # Risk Management
    MAX_DRAWDOWN: float = env.float("MAX_DRAWDOWN", 0.15)  # 15% max drawdown
    STOP_LOSS_PCT: float = env.float("STOP_LOSS_PCT", 0.02)  # 2% stop loss
    TAKE_PROFIT_PCT: float = env.float("TAKE_PROFIT_PCT", 0.04)  # 4% take profit
    
    # APIs de Corretoras (serão criptografadas)
    BINANCE_API_KEY: str = env.str("BINANCE_API_KEY", "")
    BINANCE_SECRET_KEY: str = env.str("BINANCE_SECRET_KEY", "")
    ALPACA_API_KEY: str = env.str("ALPACA_API_KEY", "")
    ALPACA_SECRET_KEY: str = env.str("ALPACA_SECRET_KEY", "")
    INTERACTIVE_BROKERS_HOST: str = env.str("IB_HOST", "localhost")
    INTERACTIVE_BROKERS_PORT: int = env.int("IB_PORT", 7497)
    
    # Market Data
    ALPHA_VANTAGE_API_KEY: str = env.str("ALPHA_VANTAGE_API_KEY", "")
    POLYGON_API_KEY: str = env.str("POLYGON_API_KEY", "")
    FINNHUB_API_KEY: str = env.str("FINNHUB_API_KEY", "")

@dataclass
class AIConfig:
    """Configurações dos modelos de IA"""
    # Model Paths
    MODEL_PATH: str = env.str("MODEL_PATH", "/app/models")
    ENSEMBLE_MODELS: list = field(default_factory=lambda: env.list("ENSEMBLE_MODELS", ["xgboost", "lightgbm", "catboost"]))
    
    # Training Configuration
    RETRAIN_INTERVAL_HOURS: int = env.int("RETRAIN_INTERVAL_HOURS", 24)
    MIN_TRAINING_SAMPLES: int = env.int("MIN_TRAINING_SAMPLES", 10000)
    FEATURE_IMPORTANCE_THRESHOLD: float = env.float("FEATURE_IMPORTANCE_THRESHOLD", 0.01)
    
    # Prediction Confidence
    MIN_PREDICTION_CONFIDENCE: float = env.float("MIN_PREDICTION_CONFIDENCE", 0.65)
    ENSEMBLE_VOTING: str = env.str("ENSEMBLE_VOTING", "soft")  # soft ou hard
    
    # News Sentiment
    NEWS_SENTIMENT_WEIGHT: float = env.float("NEWS_SENTIMENT_WEIGHT", 0.2)
    NEWS_API_KEY: str = env.str("NEWS_API_KEY", "")

@dataclass
class MonitoringConfig:
    """Configurações de monitoramento e logging"""
    # Logging
    LOG_LEVEL: str = env.str("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = env.str("LOG_FORMAT", "json")
    LOG_FILE: str = env.str("LOG_FILE", "/var/log/robotrader/app.log")
    
    # Sentry
    SENTRY_DSN: str = env.str("SENTRY_DSN", "")
    SENTRY_ENVIRONMENT: str = env.str("SENTRY_ENVIRONMENT", "production")
    
    # Prometheus
    PROMETHEUS_PORT: int = env.int("PROMETHEUS_PORT", 8000)
    METRICS_ENABLED: bool = env.bool("METRICS_ENABLED", True)
    
    # Health Checks
    HEALTH_CHECK_INTERVAL: int = env.int("HEALTH_CHECK_INTERVAL", 30)  # seconds

class Config:
    """Classe principal de configuração"""
    
    # Environment
    ENVIRONMENT: str = env.str("ENVIRONMENT", "development")
    DEBUG: bool = env.bool("DEBUG", False)
    TESTING: bool = env.bool("TESTING", False)
    
    # Flask
    SECRET_KEY: str = env.str("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # Configurações por módulo
    database = DatabaseConfig()
    redis = RedisConfig()
    influxdb = InfluxDBConfig()
    security = SecurityConfig()
    trading = TradingConfig()
    ai = AIConfig()
    monitoring = MonitoringConfig()
    
    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = database.database_url
    SQLALCHEMY_BINDS = {
        'read_replica': database.read_database_url
    }
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': database.SQLALCHEMY_POOL_SIZE,
        'max_overflow': database.SQLALCHEMY_MAX_OVERFLOW,
        'pool_timeout': database.SQLALCHEMY_POOL_TIMEOUT,
        'pool_recycle': database.SQLALCHEMY_POOL_RECYCLE,
        'pool_pre_ping': database.SQLALCHEMY_POOL_PRE_PING,
    }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida se todas as configurações críticas estão definidas"""
        critical_configs = [
            cls.security.JWT_SECRET_KEY,
            cls.security.ENCRYPTION_KEY,
            cls.database.POSTGRES_PASSWORD,
        ]
        
        missing_configs = [config for config in critical_configs if not config]
        
        if missing_configs:
            raise ValueError(f"Configurações críticas não definidas: {len(missing_configs)} itens")
        
        return True
    
    @classmethod
    def get_config_summary(cls) -> Dict[str, Any]:
        """Retorna um resumo das configurações (sem dados sensíveis)"""
        return {
            "environment": cls.ENVIRONMENT,
            "debug": cls.DEBUG,
            "database_host": cls.database.POSTGRES_HOST,
            "redis_host": cls.redis.REDIS_HOST,
            "influx_url": cls.influxdb.INFLUX_URL,
            "ai_models": cls.ai.ENSEMBLE_MODELS,
            "max_position_size": cls.trading.MAX_POSITION_SIZE,
            "log_level": cls.monitoring.LOG_LEVEL,
        }

# Configuração para diferentes ambientes
class DevelopmentConfig(Config):
    """Configuração para desenvolvimento"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Configuração para produção"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Configuração para testes"""
    DEBUG = True
    TESTING = True
    database = DatabaseConfig()
    database.POSTGRES_DB = "robotrader_test"

# Mapeamento de configurações por ambiente
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
}

def get_config(config_name: Optional[str] = None) -> Config:
    """Retorna a configuração baseada no ambiente"""
    if not config_name:
        config_name = os.getenv('ENVIRONMENT', 'development')
    
    config_class = config_by_name.get(config_name, DevelopmentConfig)
    config_instance = config_class()
    
    # Validar configurações críticas em produção
    if config_name == 'production':
        config_instance.validate_config()
    
    return config_instance

