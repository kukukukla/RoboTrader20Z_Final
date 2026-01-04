"""
RoboTrader20Z - Sistema de Banco de Dados Avançado
Configuração robusta do PostgreSQL com connection pooling, sessões otimizadas e utilitários
"""

import logging
import time
from contextlib import contextmanager
from typing import Optional, Generator, Dict, Any, List
from sqlalchemy import create_engine, event, text, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session, scoped_session
from sqlalchemy.pool import QueuePool, NullPool
from sqlalchemy.exc import SQLAlchemyError, DisconnectionError
# from sqlalchemy.engine.events import PoolEvents # Removido devido a erro de importação em versões recentes
import redis
from config import Config
from models import Base, create_tables, create_performance_indexes, setup_table_partitioning

# Configurar logging
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Gerenciador avançado de banco de dados com connection pooling e monitoramento"""
    
    def __init__(self, config: Config):
        self.config = config
        self.engine: Optional[Engine] = None
        self.read_engine: Optional[Engine] = None
        self.session_factory: Optional[sessionmaker] = None
        self.scoped_session_factory: Optional[scoped_session] = None
        self.redis_client: Optional[redis.Redis] = None
        
        # Métricas de conexão
        self.connection_metrics = {
            'total_connections': 0,
            'active_connections': 0,
            'failed_connections': 0,
            'query_count': 0,
            'slow_queries': 0,
        }
        
        self._initialize_engines()
        self._initialize_sessions()
        self._initialize_redis()
        self._setup_event_listeners()
    
    def _initialize_engines(self):
        """Inicializa os engines do SQLAlchemy com configurações otimizadas"""
        
        # Engine principal (read/write)
        self.engine = create_engine(
            self.config.database.database_url,
            poolclass=QueuePool,
            pool_size=self.config.database.SQLALCHEMY_POOL_SIZE,
            max_overflow=self.config.database.SQLALCHEMY_MAX_OVERFLOW,
            pool_timeout=self.config.database.SQLALCHEMY_POOL_TIMEOUT,
            pool_recycle=self.config.database.SQLALCHEMY_POOL_RECYCLE,
            pool_pre_ping=self.config.database.SQLALCHEMY_POOL_PRE_PING,
            echo=self.config.DEBUG,
            echo_pool=self.config.DEBUG,
            future=True,
            # Configurações específicas do PostgreSQL
            connect_args={
                "application_name": "RoboTrader20Z",
                "options": "-c timezone=UTC",
                "sslmode": "prefer",
                "connect_timeout": 10,
                
            }
        )
        
        # Engine para read replica (se configurado)
        if self.config.database.POSTGRES_READ_HOST != self.config.database.POSTGRES_HOST:
            self.read_engine = create_engine(
                self.config.database.read_database_url,
                poolclass=QueuePool,
                pool_size=max(10, self.config.database.SQLALCHEMY_POOL_SIZE // 2),
                max_overflow=max(15, self.config.database.SQLALCHEMY_MAX_OVERFLOW // 2),
                pool_timeout=self.config.database.SQLALCHEMY_POOL_TIMEOUT,
                pool_recycle=self.config.database.SQLALCHEMY_POOL_RECYCLE,
                pool_pre_ping=True,
                echo=self.config.DEBUG,
                future=True,
                connect_args={
                    "application_name": "RoboTrader20Z-ReadOnly",
                    "options": "-c timezone=UTC -c default_transaction_read_only=on",
                    "sslmode": "prefer",
                    "connect_timeout": 10,
                    
                }
            )
        else:
            self.read_engine = self.engine
        
        logger.info(f"Database engines initialized - Main: {self.config.database.POSTGRES_HOST}")
    
    def _initialize_sessions(self):
        """Inicializa as factories de sessão"""
        
        # Session factory principal
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=True,
            autocommit=False,
            expire_on_commit=False,
            future=True
        )
        
        # Scoped session para thread safety
        self.scoped_session_factory = scoped_session(self.session_factory)
        
        logger.info("Session factories initialized")
    
    def _initialize_redis(self):
        """Inicializa conexão com Redis para cache"""
        try:
            self.redis_client = redis.from_url(
                self.config.redis.redis_url,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True,
                health_check_interval=30
            )
            
            # Testar conexão
            self.redis_client.ping()
            logger.info(f"Redis connection established - {self.config.redis.REDIS_HOST}")
            
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}")
            self.redis_client = None
    
    def _setup_event_listeners(self):
        """Configura listeners de eventos para monitoramento"""
        
        @event.listens_for(self.engine, "connect")
        def receive_connect(dbapi_connection, connection_record):
            """Evento disparado quando uma nova conexão é estabelecida"""
            self.connection_metrics['total_connections'] += 1
            logger.debug("New database connection established")
        
        @event.listens_for(self.engine, "checkout")
        def receive_checkout(dbapi_connection, connection_record, connection_proxy):
            """Evento disparado quando uma conexão é retirada do pool"""
            self.connection_metrics['active_connections'] += 1
        
        @event.listens_for(self.engine, "checkin")
        def receive_checkin(dbapi_connection, connection_record):
            """Evento disparado quando uma conexão é devolvida ao pool"""
            self.connection_metrics['active_connections'] = max(0, 
                self.connection_metrics['active_connections'] - 1)
        
        @event.listens_for(self.engine, "before_cursor_execute")
        def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            """Evento disparado antes da execução de uma query"""
            context._query_start_time = time.time()
            self.connection_metrics['query_count'] += 1
        
        @event.listens_for(self.engine, "after_cursor_execute")
        def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            """Evento disparado após a execução de uma query"""
            total_time = time.time() - context._query_start_time
            
            # Log queries lentas (> 1 segundo)
            if total_time > 1.0:
                self.connection_metrics['slow_queries'] += 1
                logger.warning(f"Slow query detected: {total_time:.2f}s - {statement[:100]}...")
        
        @event.listens_for(self.engine, "handle_error")
        def receive_handle_error(exception_context):
            """Evento disparado quando ocorre um erro de conexão"""
            self.connection_metrics['failed_connections'] += 1
            logger.error(f"Database error: {exception_context.original_exception}")
    
    @contextmanager
    def get_session(self, read_only: bool = False) -> Generator[Session, None, None]:
        """
        Context manager para obter uma sessão do banco de dados
        
        Args:
            read_only: Se True, usa a read replica (se disponível)
        
        Yields:
            Session: Sessão do SQLAlchemy
        """
        engine = self.read_engine if read_only else self.engine
        session = sessionmaker(bind=engine, expire_on_commit=False)()
        
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()
    
    def get_scoped_session(self) -> scoped_session:
        """Retorna uma scoped session thread-safe"""
        return self.scoped_session_factory
    
    def execute_raw_sql(self, sql: str, parameters: Optional[Dict] = None, 
                       read_only: bool = False) -> Any:
        """
        Executa SQL raw de forma segura
        
        Args:
            sql: Query SQL
            parameters: Parâmetros da query
            read_only: Se True, usa read replica
        
        Returns:
            Resultado da query
        """
        engine = self.read_engine if read_only else self.engine
        
        with engine.connect() as conn:
            result = conn.execute(text(sql), parameters or {})
            if not read_only:
                conn.commit()
            return result
    
    def check_connection_health(self) -> Dict[str, Any]:
        """
        Verifica a saúde das conexões do banco de dados
        
        Returns:
            Dict com informações de saúde
        """
        health_info = {
            'main_db': {'status': 'unknown', 'latency_ms': None},
            'read_db': {'status': 'unknown', 'latency_ms': None},
            'redis': {'status': 'unknown', 'latency_ms': None},
            'pool_info': self.get_pool_info(),
            'metrics': self.connection_metrics.copy()
        }
        
        # Testar conexão principal
        try:
            start_time = time.time()
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            health_info['main_db'] = {
                'status': 'healthy',
                'latency_ms': round((time.time() - start_time) * 1000, 2)
            }
        except Exception as e:
            health_info['main_db'] = {'status': 'unhealthy', 'error': str(e)}
        
        # Testar read replica
        try:
            start_time = time.time()
            with self.read_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            health_info['read_db'] = {
                'status': 'healthy',
                'latency_ms': round((time.time() - start_time) * 1000, 2)
            }
        except Exception as e:
            health_info['read_db'] = {'status': 'unhealthy', 'error': str(e)}
        
        # Testar Redis
        if self.redis_client:
            try:
                start_time = time.time()
                self.redis_client.ping()
                health_info['redis'] = {
                    'status': 'healthy',
                    'latency_ms': round((time.time() - start_time) * 1000, 2)
                }
            except Exception as e:
                health_info['redis'] = {'status': 'unhealthy', 'error': str(e)}
        else:
            health_info['redis'] = {'status': 'disabled'}
        
        return health_info
    
    def get_pool_info(self) -> Dict[str, Any]:
        """Retorna informações sobre o pool de conexões"""
        pool = self.engine.pool
        
        return {
            'pool_size': pool.size(),
            'checked_in': pool.checkedin(),
            'checked_out': pool.checkedout(),
            'overflow': pool.overflow(),
            'invalid': pool.invalid(),
        }
    
    def create_database_schema(self):
        """Cria o schema completo do banco de dados"""
        logger.info("Creating database schema...")
        
        try:
            # Criar todas as tabelas
            create_tables(self.engine)
            logger.info("Base tables created successfully")
            
            # Criar índices de performance
            create_performance_indexes(self.engine)
            logger.info("Performance indexes created successfully")
            
            # Configurar particionamento
            setup_table_partitioning(self.engine)
            logger.info("Table partitioning configured successfully")
            
            # Criar extensões PostgreSQL necessárias
            self._create_postgres_extensions()
            
            logger.info("Database schema creation completed")
            
        except Exception as e:
            logger.error(f"Error creating database schema: {e}")
            raise
    
    def _create_postgres_extensions(self):
        """Cria extensões necessárias do PostgreSQL"""
        extensions = [
            "CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\"",  # Para UUIDs
            "CREATE EXTENSION IF NOT EXISTS \"pg_stat_statements\"",  # Para monitoramento de queries
            "CREATE EXTENSION IF NOT EXISTS \"pg_trgm\"",  # Para busca de texto
            "CREATE EXTENSION IF NOT EXISTS \"btree_gin\"",  # Para índices GIN em colunas numéricas
        ]
        
        with self.engine.connect() as conn:
            for extension in extensions:
                try:
                    conn.execute(text(extension))
                    logger.debug(f"Extension created: {extension}")
                except Exception as e:
                    logger.warning(f"Could not create extension {extension}: {e}")
            
            conn.commit()
    
    def backup_database(self, backup_path: str) -> bool:
        """
        Cria backup do banco de dados
        
        Args:
            backup_path: Caminho para salvar o backup
        
        Returns:
            True se o backup foi criado com sucesso
        """
        import subprocess
        import os
        
        try:
            # Configurar variáveis de ambiente para pg_dump
            env = os.environ.copy()
            env['PGPASSWORD'] = self.config.database.POSTGRES_PASSWORD
            
            # Comando pg_dump
            cmd = [
                'pg_dump',
                '-h', self.config.database.POSTGRES_HOST,
                '-p', str(self.config.database.POSTGRES_PORT),
                '-U', self.config.database.POSTGRES_USER,
                '-d', self.config.database.POSTGRES_DB,
                '-f', backup_path,
                '--verbose',
                '--no-password'
            ]
            
            # Executar backup
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Database backup created successfully: {backup_path}")
                return True
            else:
                logger.error(f"Database backup failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error creating database backup: {e}")
            return False
    
    def optimize_database(self):
        """Executa otimizações no banco de dados"""
        optimizations = [
            "VACUUM ANALYZE;",  # Limpa e atualiza estatísticas
            "REINDEX DATABASE {};".format(self.config.database.POSTGRES_DB),  # Reconstrói índices
        ]
        
        logger.info("Starting database optimization...")
        
        with self.engine.connect() as conn:
            for optimization in optimizations:
                try:
                    logger.info(f"Executing: {optimization}")
                    conn.execute(text(optimization))
                    conn.commit()
                except Exception as e:
                    logger.warning(f"Optimization failed {optimization}: {e}")
        
        logger.info("Database optimization completed")
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do banco de dados"""
        stats_queries = {
            'database_size': """
                SELECT pg_size_pretty(pg_database_size(current_database())) as size
            """,
            'table_sizes': """
                SELECT 
                    schemaname,
                    tablename,
                    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
                    pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
                FROM pg_tables 
                WHERE schemaname = 'public'
                ORDER BY size_bytes DESC
                LIMIT 10
            """,
            'connection_stats': """
                SELECT 
                    state,
                    count(*) as count
                FROM pg_stat_activity 
                WHERE datname = current_database()
                GROUP BY state
            """,
            'slow_queries': """
                SELECT 
                    query,
                    calls,
                    total_time,
                    mean_time,
                    rows
                FROM pg_stat_statements 
                ORDER BY mean_time DESC 
                LIMIT 5
            """ if self._extension_exists('pg_stat_statements') else None
        }
        
        stats = {}
        
        with self.read_engine.connect() as conn:
            for stat_name, query in stats_queries.items():
                if query is None:
                    continue
                    
                try:
                    result = conn.execute(text(query))
                    stats[stat_name] = [dict(row) for row in result]
                except Exception as e:
                    logger.warning(f"Could not get {stat_name}: {e}")
                    stats[stat_name] = []
        
        return stats
    
    def _extension_exists(self, extension_name: str) -> bool:
        """Verifica se uma extensão PostgreSQL existe"""
        try:
            with self.read_engine.connect() as conn:
                result = conn.execute(text(
                    "SELECT 1 FROM pg_extension WHERE extname = :ext_name"
                ), {"ext_name": extension_name})
                return result.fetchone() is not None
        except:
            return False
    
    def close_all_connections(self):
        """Fecha todas as conexões do pool"""
        if self.engine:
            self.engine.dispose()
            logger.info("Main engine disposed")
        
        if self.read_engine and self.read_engine != self.engine:
            self.read_engine.dispose()
            logger.info("Read engine disposed")
        
        if self.scoped_session_factory:
            self.scoped_session_factory.remove()
            logger.info("Scoped sessions removed")
        
        if self.redis_client:
            self.redis_client.close()
            logger.info("Redis connection closed")

# Instância global do gerenciador de banco de dados
db_manager: Optional[DatabaseManager] = None

def initialize_database(config: Config) -> DatabaseManager:
    """
    Inicializa o gerenciador de banco de dados
    
    Args:
        config: Configuração da aplicação
    
    Returns:
        DatabaseManager: Instância do gerenciador
    """
    global db_manager
    
    if db_manager is None:
        db_manager = DatabaseManager(config)
        logger.info("Database manager initialized")
    
    return db_manager

def get_database_manager() -> Optional[DatabaseManager]:
    """Retorna a instância global do gerenciador de banco de dados"""
    return db_manager

# Context managers para facilitar o uso
@contextmanager
def get_db_session(read_only: bool = False) -> Generator[Session, None, None]:
    """Context manager simplificado para obter sessão do banco"""
    if db_manager is None:
        raise RuntimeError("Database manager not initialized")
    
    with db_manager.get_session(read_only=read_only) as session:
        yield session

def get_redis_client() -> Optional[redis.Redis]:
    """Retorna o cliente Redis"""
    if db_manager is None:
        return None
    return db_manager.redis_client

# Decorador para retry de operações de banco
def db_retry(max_attempts: int = 3, delay: float = 1.0):
    """
    Decorador para retry automático de operações de banco de dados
    
    Args:
        max_attempts: Número máximo de tentativas
        delay: Delay entre tentativas em segundos
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except (DisconnectionError, SQLAlchemyError) as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        logger.warning(f"Database operation failed (attempt {attempt + 1}): {e}")
                        time.sleep(delay * (2 ** attempt))  # Exponential backoff
                    else:
                        logger.error(f"Database operation failed after {max_attempts} attempts")
            
            raise last_exception
        
        return wrapper
    return decorator

