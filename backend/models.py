"""
RoboTrader20Z - Modelos de Dados Avançados
Estrutura completa de banco de dados PostgreSQL para sistema de trading
"""

from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum as PyEnum
from typing import Optional, Dict, Any, List
from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, 
    Text, ForeignKey, Index, UniqueConstraint, CheckConstraint,
    JSON, Float, BigInteger, Enum
)
from sqlalchemy.types import Numeric as SQLDecimal
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, backref
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

# Enums para tipos de dados
class UserRole(PyEnum):
    """Roles de usuário no sistema"""
    ADMIN = "admin"
    TRADER = "trader"
    VIEWER = "viewer"
    API_USER = "api_user"

class UserStatus(PyEnum):
    """Status do usuário"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

class OrderType(PyEnum):
    """Tipos de ordem"""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"
    TRAILING_STOP = "trailing_stop"

class OrderSide(PyEnum):
    """Lado da ordem"""
    BUY = "buy"
    SELL = "sell"

class OrderStatus(PyEnum):
    """Status da ordem"""
    PENDING = "pending"
    OPEN = "open"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    EXPIRED = "expired"

class PositionStatus(PyEnum):
    """Status da posição"""
    OPEN = "open"
    CLOSED = "closed"
    PARTIALLY_CLOSED = "partially_closed"

class StrategyStatus(PyEnum):
    """Status da estratégia"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PAUSED = "paused"
    BACKTESTING = "backtesting"

class ExchangeType(PyEnum):
    """Tipos de exchange"""
    BINANCE = "binance"
    ALPACA = "alpaca"
    INTERACTIVE_BROKERS = "interactive_brokers"
    COINBASE = "coinbase"
    KRAKEN = "kraken"

class AssetType(PyEnum):
    """Tipos de ativo"""
    STOCK = "stock"
    CRYPTO = "crypto"
    FOREX = "forex"
    COMMODITY = "commodity"
    INDEX = "index"
    OPTION = "option"
    FUTURE = "future"

# Modelos de Dados

class User(Base):
    """Modelo de usuário com autenticação avançada"""
    __tablename__ = 'users'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Informações pessoais
    first_name = Column(String(100))
    last_name = Column(String(100))
    phone = Column(String(20))
    
    # Status e permissões
    role = Column(Enum(UserRole), default=UserRole.TRADER, nullable=False)
    status = Column(Enum(UserStatus), default=UserStatus.PENDING_VERIFICATION, nullable=False)
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Autenticação avançada
    mfa_enabled = Column(Boolean, default=False)
    mfa_secret = Column(String(32))  # TOTP secret
    backup_codes = Column(ARRAY(String(10)))  # Códigos de backup
    
    # Configurações de segurança
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime(timezone=True))
    last_login = Column(DateTime(timezone=True))
    last_password_change = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relacionamentos
    portfolios = relationship("Portfolio", back_populates="user", cascade="all, delete-orphan")
    api_keys = relationship("UserAPIKey", back_populates="user", cascade="all, delete-orphan")
    strategies = relationship("TradingStrategy", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    
    # Índices
    __table_args__ = (
        Index('idx_user_email_status', 'email', 'status'),
        Index('idx_user_username_active', 'username', 'is_active'),
    )
    
    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"

class UserSession(Base):
    """Sessões de usuário para controle de autenticação"""
    __tablename__ = 'user_sessions'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    
    # Token information
    access_token_jti = Column(String(36), unique=True, nullable=False)
    refresh_token_jti = Column(String(36), unique=True, nullable=False)
    
    # Session details
    ip_address = Column(String(45))  # IPv6 support
    user_agent = Column(Text)
    device_fingerprint = Column(String(64))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    last_activity = Column(DateTime(timezone=True), default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True))
    
    # Relacionamentos
    user = relationship("User", back_populates="sessions")
    
    # Índices
    __table_args__ = (
        Index('idx_session_user_active', 'user_id', 'revoked_at'),
        Index('idx_session_tokens', 'access_token_jti', 'refresh_token_jti'),
    )

class UserAPIKey(Base):
    """Chaves de API das corretoras (criptografadas)"""
    __tablename__ = 'user_api_keys'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    
    # Exchange information
    exchange = Column(Enum(ExchangeType), nullable=False)
    exchange_account_id = Column(String(100))
    
    # Encrypted credentials
    api_key_encrypted = Column(Text, nullable=False)
    secret_key_encrypted = Column(Text, nullable=False)
    passphrase_encrypted = Column(Text)  # Para alguns exchanges
    
    # Configuration
    is_testnet = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    permissions = Column(JSONB)  # Permissões específicas da API
    
    # Rate limiting
    rate_limit_per_minute = Column(Integer, default=100)
    last_request_time = Column(DateTime(timezone=True))
    request_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    last_used = Column(DateTime(timezone=True))
    
    # Relacionamentos
    user = relationship("User", back_populates="api_keys")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('user_id', 'exchange', 'is_testnet', name='uq_user_exchange_testnet'),
        Index('idx_api_key_user_exchange', 'user_id', 'exchange', 'is_active'),
    )

class Portfolio(Base):
    """Portfolio de investimentos do usuário"""
    __tablename__ = 'portfolios'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    
    # Portfolio details
    name = Column(String(100), nullable=False)
    description = Column(Text)
    currency = Column(String(3), default='USD', nullable=False)  # ISO currency code
    
    # Balance information
    initial_balance = Column(SQLDecimal(20, 8), nullable=False)
    current_balance = Column(SQLDecimal(20, 8), nullable=False)
    available_balance = Column(SQLDecimal(20, 8), nullable=False)
    reserved_balance = Column(SQLDecimal(20, 8), default=0)
    
    # Performance metrics
    total_return = Column(SQLDecimal(10, 4), default=0)  # Percentage
    total_return_amount = Column(SQLDecimal(20, 8), default=0)
    max_drawdown = Column(SQLDecimal(10, 4), default=0)
    sharpe_ratio = Column(Float)
    sortino_ratio = Column(Float)
    
    # Risk management
    max_position_size = Column(SQLDecimal(10, 4), default=10.0)  # Percentage
    max_daily_loss = Column(SQLDecimal(10, 4), default=5.0)  # Percentage
    stop_loss_enabled = Column(Boolean, default=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_paper_trading = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relacionamentos
    user = relationship("User", back_populates="portfolios")
    positions = relationship("Position", back_populates="portfolio", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="portfolio", cascade="all, delete-orphan")
    strategies = relationship("TradingStrategy", back_populates="portfolio", cascade="all, delete-orphan")
    
    # Índices
    __table_args__ = (
        Index('idx_portfolio_user_active', 'user_id', 'is_active'),
        CheckConstraint('current_balance >= 0', name='check_positive_balance'),
        CheckConstraint('max_position_size > 0 AND max_position_size <= 100', name='check_position_size_range'),
    )

class Asset(Base):
    """Informações dos ativos negociáveis"""
    __tablename__ = 'assets'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Asset identification
    symbol = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    asset_type = Column(Enum(AssetType), nullable=False)
    
    # Market information
    exchange = Column(String(50))
    sector = Column(String(100))
    industry = Column(String(100))
    market_cap = Column(BigInteger)
    
    # Trading information
    min_order_size = Column(SQLDecimal(20, 8))
    max_order_size = Column(SQLDecimal(20, 8))
    price_precision = Column(Integer, default=2)
    quantity_precision = Column(Integer, default=8)
    
    # Status
    is_tradeable = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    
    # Metadata
    asset_metadata = Column(JSONB)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relacionamentos
    positions = relationship("Position", back_populates="asset")
    orders = relationship("Order", back_populates="asset")
    price_history = relationship("PriceHistory", back_populates="asset", cascade="all, delete-orphan")
    
    # Índices
    __table_args__ = (
        Index('idx_asset_type_tradeable', 'asset_type', 'is_tradeable'),
        Index('idx_asset_exchange_active', 'exchange', 'is_active'),
    )

class Position(Base):
    """Posições abertas no portfolio"""
    __tablename__ = 'positions'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    portfolio_id = Column(UUID(as_uuid=True), ForeignKey('portfolios.id'), nullable=False)
    asset_id = Column(UUID(as_uuid=True), ForeignKey('assets.id'), nullable=False)
    strategy_id = Column(UUID(as_uuid=True), ForeignKey('trading_strategies.id'))
    
    # Position details
    side = Column(Enum(OrderSide), nullable=False)  # LONG or SHORT
    quantity = Column(SQLDecimal(20, 8), nullable=False)
    average_price = Column(SQLDecimal(20, 8), nullable=False)
    current_price = Column(SQLDecimal(20, 8))
    
    # Financial metrics
    cost_basis = Column(SQLDecimal(20, 8), nullable=False)
    market_value = Column(SQLDecimal(20, 8))
    unrealized_pnl = Column(SQLDecimal(20, 8), default=0)
    realized_pnl = Column(SQLDecimal(20, 8), default=0)
    
    # Risk management
    stop_loss_price = Column(SQLDecimal(20, 8))
    take_profit_price = Column(SQLDecimal(20, 8))
    trailing_stop_distance = Column(SQLDecimal(10, 4))
    
    # Status
    status = Column(Enum(PositionStatus), default=PositionStatus.OPEN, nullable=False)
    
    # Timestamps
    opened_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    closed_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Relacionamentos
    portfolio = relationship("Portfolio", back_populates="positions")
    asset = relationship("Asset", back_populates="positions")
    strategy = relationship("TradingStrategy", back_populates="positions")
    orders = relationship("Order", back_populates="position")
    
    # Índices
    __table_args__ = (
        Index('idx_position_portfolio_status', 'portfolio_id', 'status'),
        Index('idx_position_asset_status', 'asset_id', 'status'),
        Index('idx_position_strategy', 'strategy_id'),
        CheckConstraint('quantity > 0', name='check_positive_quantity'),
        CheckConstraint('average_price > 0', name='check_positive_price'),
    )

class Order(Base):
    """Ordens de compra e venda"""
    __tablename__ = 'orders'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    portfolio_id = Column(UUID(as_uuid=True), ForeignKey('portfolios.id'), nullable=False)
    asset_id = Column(UUID(as_uuid=True), ForeignKey('assets.id'), nullable=False)
    position_id = Column(UUID(as_uuid=True), ForeignKey('positions.id'))
    strategy_id = Column(UUID(as_uuid=True), ForeignKey('trading_strategies.id'))
    
    # Order identification
    external_order_id = Column(String(100))  # ID da corretora
    client_order_id = Column(String(100), unique=True, nullable=False)
    
    # Order details
    order_type = Column(Enum(OrderType), nullable=False)
    side = Column(Enum(OrderSide), nullable=False)
    quantity = Column(SQLDecimal(20, 8), nullable=False)
    price = Column(SQLDecimal(20, 8))  # NULL para market orders
    stop_price = Column(SQLDecimal(20, 8))  # Para stop orders
    
    # Execution details
    filled_quantity = Column(SQLDecimal(20, 8), default=0)
    average_fill_price = Column(SQLDecimal(20, 8))
    commission = Column(SQLDecimal(20, 8), default=0)
    
    # Status and timing
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    time_in_force = Column(String(10), default='GTC')  # GTC, IOC, FOK, DAY
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    submitted_at = Column(DateTime(timezone=True))
    filled_at = Column(DateTime(timezone=True))
    cancelled_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    
    # Metadata
    asset_metadata = Column(JSONB)  # Dados específicos da exchange
    
    # Relacionamentos
    portfolio = relationship("Portfolio", back_populates="orders")
    asset = relationship("Asset", back_populates="orders")
    position = relationship("Position", back_populates="orders")
    strategy = relationship("TradingStrategy", back_populates="orders")
    executions = relationship("OrderExecution", back_populates="order", cascade="all, delete-orphan")
    
    # Índices
    __table_args__ = (
        Index('idx_order_portfolio_status', 'portfolio_id', 'status'),
        Index('idx_order_asset_created', 'asset_id', 'created_at'),
        Index('idx_order_strategy', 'strategy_id'),
        Index('idx_order_external_id', 'external_order_id'),
        CheckConstraint('quantity > 0', name='check_positive_order_quantity'),
        CheckConstraint('filled_quantity >= 0', name='check_non_negative_filled'),
        CheckConstraint('filled_quantity <= quantity', name='check_filled_not_exceed_quantity'),
    )

class OrderExecution(Base):
    """Execuções parciais de ordens"""
    __tablename__ = 'order_executions'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey('orders.id'), nullable=False)
    
    # Execution details
    execution_id = Column(String(100))  # ID da execução na exchange
    quantity = Column(SQLDecimal(20, 8), nullable=False)
    price = Column(SQLDecimal(20, 8), nullable=False)
    commission = Column(SQLDecimal(20, 8), default=0)
    
    # Timestamps
    executed_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    
    # Relacionamentos
    order = relationship("Order", back_populates="executions")
    
    # Índices
    __table_args__ = (
        Index('idx_execution_order_time', 'order_id', 'executed_at'),
        CheckConstraint('quantity > 0', name='check_positive_execution_quantity'),
        CheckConstraint('price > 0', name='check_positive_execution_price'),
    )

class TradingStrategy(Base):
    """Estratégias de trading"""
    __tablename__ = 'trading_strategies'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    portfolio_id = Column(UUID(as_uuid=True), ForeignKey('portfolios.id'), nullable=False)
    
    # Strategy details
    name = Column(String(100), nullable=False)
    description = Column(Text)
    strategy_type = Column(String(50), nullable=False)  # momentum, mean_reversion, etc.
    
    # Configuration
    parameters = Column(JSONB, nullable=False)  # Parâmetros da estratégia
    risk_parameters = Column(JSONB)  # Parâmetros de risco
    
    # Allocation
    allocated_capital = Column(SQLDecimal(20, 8), nullable=False)
    max_positions = Column(Integer, default=10)
    
    # Performance metrics
    total_return = Column(SQLDecimal(10, 4), default=0)
    win_rate = Column(SQLDecimal(5, 2), default=0)
    profit_factor = Column(Float)
    max_drawdown = Column(SQLDecimal(10, 4), default=0)
    sharpe_ratio = Column(Float)
    
    # Status
    status = Column(Enum(StrategyStatus), default=StrategyStatus.INACTIVE, nullable=False)
    is_active = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    last_run = Column(DateTime(timezone=True))
    
    # Relacionamentos
    user = relationship("User", back_populates="strategies")
    portfolio = relationship("Portfolio", back_populates="strategies")
    positions = relationship("Position", back_populates="strategy")
    orders = relationship("Order", back_populates="strategy")
    backtests = relationship("BacktestResult", back_populates="strategy", cascade="all, delete-orphan")
    
    # Índices
    __table_args__ = (
        Index('idx_strategy_user_status', 'user_id', 'status'),
        Index('idx_strategy_portfolio_active', 'portfolio_id', 'is_active'),
        CheckConstraint('allocated_capital > 0', name='check_positive_capital'),
        CheckConstraint('max_positions > 0', name='check_positive_max_positions'),
    )

class BacktestResult(Base):
    """Resultados de backtesting"""
    __tablename__ = 'backtest_results'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id = Column(UUID(as_uuid=True), ForeignKey('trading_strategies.id'), nullable=False)
    
    # Backtest configuration
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    initial_capital = Column(SQLDecimal(20, 8), nullable=False)
    
    # Performance metrics
    final_capital = Column(SQLDecimal(20, 8), nullable=False)
    total_return = Column(SQLDecimal(10, 4), nullable=False)
    annual_return = Column(SQLDecimal(10, 4))
    max_drawdown = Column(SQLDecimal(10, 4))
    sharpe_ratio = Column(Float)
    sortino_ratio = Column(Float)
    calmar_ratio = Column(Float)
    
    # Trading statistics
    total_trades = Column(Integer, default=0)
    winning_trades = Column(Integer, default=0)
    losing_trades = Column(Integer, default=0)
    win_rate = Column(SQLDecimal(5, 2))
    profit_factor = Column(Float)
    
    # Detailed results
    equity_curve = Column(JSONB)  # Array de valores do portfolio ao longo do tempo
    trade_history = Column(JSONB)  # Histórico detalhado de trades
    metrics_breakdown = Column(JSONB)  # Métricas detalhadas
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    
    # Relacionamentos
    strategy = relationship("TradingStrategy", back_populates="backtests")
    
    # Índices
    __table_args__ = (
        Index('idx_backtest_strategy_date', 'strategy_id', 'created_at'),
        CheckConstraint('end_date > start_date', name='check_valid_date_range'),
        CheckConstraint('initial_capital > 0', name='check_positive_initial_capital'),
    )

class PriceHistory(Base):
    """Histórico de preços dos ativos"""
    __tablename__ = 'price_history'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    asset_id = Column(UUID(as_uuid=True), ForeignKey('assets.id'), nullable=False)
    
    # OHLCV data
    timestamp = Column(DateTime(timezone=True), nullable=False)
    open_price = Column(SQLDecimal(20, 8), nullable=False)
    high_price = Column(SQLDecimal(20, 8), nullable=False)
    low_price = Column(SQLDecimal(20, 8), nullable=False)
    close_price = Column(SQLDecimal(20, 8), nullable=False)
    volume = Column(SQLDecimal(20, 8), default=0)
    
    # Timeframe
    timeframe = Column(String(10), nullable=False)  # 1m, 5m, 1h, 1d, etc.
    
    # Relacionamentos
    asset = relationship("Asset", back_populates="price_history")
    
    # Índices e constraints
    __table_args__ = (
        UniqueConstraint('asset_id', 'timestamp', 'timeframe', name='uq_price_asset_time_frame'),
        Index('idx_price_asset_timeframe_timestamp', 'asset_id', 'timeframe', 'timestamp'),
        Index('idx_price_timestamp_desc', 'timestamp', postgresql_using='btree'),
        CheckConstraint('open_price > 0', name='check_positive_open'),
        CheckConstraint('high_price > 0', name='check_positive_high'),
        CheckConstraint('low_price > 0', name='check_positive_low'),
        CheckConstraint('close_price > 0', name='check_positive_close'),
        CheckConstraint('high_price >= low_price', name='check_high_gte_low'),
        CheckConstraint('volume >= 0', name='check_non_negative_volume'),
    )

class SystemMetrics(Base):
    """Métricas do sistema para monitoramento"""
    __tablename__ = 'system_metrics'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Metric details
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    metric_unit = Column(String(20))
    
    # Context
    component = Column(String(50))  # trading_engine, ai_model, etc.
    environment = Column(String(20))  # production, staging, etc.
    
    # Metadata
    tags = Column(JSONB)  # Tags adicionais para filtragem
    
    # Timestamp
    timestamp = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    
    # Índices
    __table_args__ = (
        Index('idx_metrics_name_timestamp', 'metric_name', 'timestamp'),
        Index('idx_metrics_component_timestamp', 'component', 'timestamp'),
    )

# Função para criar todas as tabelas
def create_tables(engine):
    """Cria todas as tabelas no banco de dados"""
    Base.metadata.create_all(bind=engine)

# Função para criar índices adicionais de performance
def create_performance_indexes(engine):
    """Cria índices adicionais para otimização de performance"""
    with engine.connect() as conn:
        # Índices compostos para consultas frequentes
        conn.execute("""
            CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_portfolio_asset_status 
            ON orders (portfolio_id, asset_id, status);
        """)
        
        conn.execute("""
            CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_positions_portfolio_asset_status 
            ON positions (portfolio_id, asset_id, status);
        """)
        
        conn.execute("""
            CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_price_history_asset_timeframe_recent 
            ON price_history (asset_id, timeframe, timestamp DESC) 
            WHERE timestamp > NOW() - INTERVAL '30 days';
        """)
        
        # Índices parciais para dados ativos
        conn.execute("""
            CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_active_verified 
            ON users (id, username) 
            WHERE is_active = true AND is_verified = true;
        """)
        
        conn.execute("""
            CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_portfolios_active_paper 
            ON portfolios (user_id, id) 
            WHERE is_active = true;
        """)
        
        conn.commit()

# Função para configurar particionamento de tabelas
def setup_table_partitioning(engine):
    """Configura particionamento para tabelas com grandes volumes de dados"""
    with engine.connect() as conn:
        # Particionamento da tabela price_history por mês
        conn.execute("""
            -- Criar tabela particionada para price_history
            CREATE TABLE IF NOT EXISTS price_history_partitioned (
                LIKE price_history INCLUDING ALL
            ) PARTITION BY RANGE (timestamp);
        """)
        
        # Criar partições para os próximos 12 meses
        for i in range(12):
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS price_history_y2024m{i+1:02d} 
                PARTITION OF price_history_partitioned 
                FOR VALUES FROM ('{2024}-{i+1:02d}-01') TO ('{2024}-{i+2:02d}-01');
            """)
        
        conn.commit()

def __repr__(self):
    return f"<{self.__class__.__name__}(id='{self.id}')>"

# Adicionar __repr__ a todos os modelos
for cls in Base.registry._class_registry.values():
    if hasattr(cls, '__tablename__'):
        cls.__repr__ = __repr__

