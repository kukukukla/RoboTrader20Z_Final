"""
RoboTrader20Z - Aplicação Principal Avançada
Sistema completo de trading algorítmico com IA, backtesting, gerenciamento de risco e APIs
"""

import os
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import structlog

# Módulos internos
from config import get_config, Config
from database import initialize_database, get_database_manager, get_db_session
from auth import initialize_auth, get_auth_manager, require_auth, require_role, require_verified_user
from ai_models import initialize_ai_manager, get_ai_manager, PredictionType
from backtesting_engine import AdvancedBacktestEngine
from risk_management import initialize_risk_manager, get_risk_manager
from trading_credentials_manager import initialize_credentials_manager, get_credentials_manager
from models import UserRole, User, Portfolio, Position, Asset

# Configurar logging estruturado
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)

def create_app(config_name: Optional[str] = None) -> Flask:
    """
    Factory para criar aplicação Flask
    
    Args:
        config_name: Nome da configuração (development, production, testing)
        
    Returns:
        Aplicação Flask configurada
    """
    app = Flask(__name__)
    
    # Carregar configuração
    config = get_config(config_name)
    app.config.from_object(config)
    
    # Configurar CORS
    CORS(app, origins=config.security.CORS_ORIGINS, supports_credentials=True)
    
    # Configurar rate limiting
    limiter = Limiter(
        key_func=get_remote_address,
        app=app,
        storage_uri=config.security.RATELIMIT_STORAGE_URL,
        default_limits=[config.security.RATELIMIT_DEFAULT]
    )
    
    # Configurar SocketIO
    socketio = SocketIO(
        app, 
        cors_allowed_origins=config.security.CORS_ORIGINS,
        async_mode='threading'
    )
    
    # Inicializar componentes
    db_manager = initialize_database(config)
    auth_manager = initialize_auth(config, app)
    ai_manager = initialize_ai_manager(config)
    risk_manager = initialize_risk_manager()
    credentials_manager = initialize_credentials_manager(config)
    
    # Armazenar instâncias no app context
    app.db_manager = db_manager
    app.auth_manager = auth_manager
    app.ai_manager = ai_manager
    app.risk_manager = risk_manager
    app.credentials_manager = credentials_manager
    app.socketio = socketio
    app.limiter = limiter
    
    # Registrar blueprints
    register_blueprints(app)
    
    # Configurar handlers de erro
    register_error_handlers(app)
    
    # Configurar hooks de request
    register_request_hooks(app)
    
    # Configurar eventos WebSocket
    register_socketio_events(socketio)
    
    logger.info("RoboTrader20Z application created", config_name=config_name)
    
    return app

def register_blueprints(app: Flask):
    """Registra blueprints da aplicação"""
    
    # Blueprint de autenticação
    from flask import Blueprint
    auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
    
    @auth_bp.route('/register', methods=['POST'])
    @app.limiter.limit("3 per hour")
    def register():
        """Registra novo usuário"""
        try:
            data = request.get_json()
            
            result = app.auth_manager.register_user(
                username=data['username'],
                email=data['email'],
                password=data['password'],
                first_name=data.get('first_name'),
                last_name=data.get('last_name'),
                phone=data.get('phone')
            )
            
            logger.info("User registered", username=data['username'])
            return jsonify({'success': True, 'user': result}), 201
            
        except Exception as e:
            logger.error("Registration failed", error=str(e))
            return jsonify({'error': str(e)}), 400
    
    @auth_bp.route('/login', methods=['POST'])
    @app.limiter.limit("5 per minute")
    def login():
        """Autentica usuário"""
        try:
            data = request.get_json()
            
            tokens = app.auth_manager.authenticate_user(
                username_or_email=data['username_or_email'],
                password=data['password'],
                mfa_code=data.get('mfa_code'),
                device_info=data.get('device_info', {})
            )
            
            logger.info("User logged in", username=data['username_or_email'])
            return jsonify({'success': True, **tokens}), 200
            
        except Exception as e:
            logger.error("Login failed", error=str(e))
            return jsonify({'error': str(e)}), 401
    
    @auth_bp.route('/refresh', methods=['POST'])
    def refresh_token():
        """Renova access token"""
        try:
            data = request.get_json()
            refresh_token = data['refresh_token']
            
            new_tokens = app.auth_manager.refresh_access_token(refresh_token)
            
            return jsonify({'success': True, **new_tokens}), 200
            
        except Exception as e:
            logger.error("Token refresh failed", error=str(e))
            return jsonify({'error': str(e)}), 401
    
    @auth_bp.route('/logout', methods=['POST'])
    @require_auth
    def logout():
        """Faz logout do usuário"""
        try:
            data = request.get_json()
            
            success = app.auth_manager.logout_user(
                access_token=data.get('access_token'),
                refresh_token=data.get('refresh_token')
            )
            
            return jsonify({'success': success}), 200
            
        except Exception as e:
            logger.error("Logout failed", error=str(e))
            return jsonify({'error': str(e)}), 400
    
    app.register_blueprint(auth_bp)
    
    # Blueprint de IA e predições
    ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')
    
    @ai_bp.route('/predict/<symbol>', methods=['GET'])
    @require_auth
    @require_verified_user
    def get_prediction(symbol: str):
        """Obtém predição de IA para um ativo"""
        try:
            prediction_type = request.args.get('type', 'return')
            confidence_threshold = float(request.args.get('confidence', 0.6))
            
            prediction_enum = PredictionType(prediction_type)
            
            prediction = app.ai_manager.get_prediction(
                symbol=symbol.upper(),
                prediction_type=prediction_enum,
                confidence_threshold=confidence_threshold
            )
            
            if prediction:
                result = {
                    'symbol': prediction.symbol,
                    'prediction_type': prediction.prediction_type.value,
                    'prediction': prediction.prediction,
                    'confidence': prediction.confidence,
                    'timestamp': prediction.timestamp.isoformat(),
                    'model_name': prediction.model_name
                }
                
                logger.info("Prediction generated", symbol=symbol, prediction=prediction.prediction)
                return jsonify({'success': True, 'prediction': result}), 200
            else:
                return jsonify({'success': False, 'message': 'No prediction available'}), 404
                
        except Exception as e:
            logger.error("Prediction failed", symbol=symbol, error=str(e))
            return jsonify({'error': str(e)}), 400
    
    @ai_bp.route('/train/<symbol>', methods=['POST'])
    @require_auth
    @require_role(UserRole.ADMIN)
    def train_models(symbol: str):
        """Treina modelos de IA para um ativo"""
        try:
            data = request.get_json()
            start_date = datetime.fromisoformat(data['start_date'])
            end_date = datetime.fromisoformat(data['end_date'])
            
            # Executar treinamento em background (em produção, usar Celery)
            results = app.ai_manager.train_all_models(symbol.upper(), start_date, end_date)
            
            logger.info("Model training completed", symbol=symbol, results=results)
            return jsonify({'success': True, 'results': results}), 200
            
        except Exception as e:
            logger.error("Model training failed", symbol=symbol, error=str(e))
            return jsonify({'error': str(e)}), 400
    
    app.register_blueprint(ai_bp)
    
    # Blueprint de backtesting
    backtest_bp = Blueprint('backtest', __name__, url_prefix='/api/backtest')
    
    @backtest_bp.route('/run', methods=['POST'])
    @require_auth
    @require_verified_user
    def run_backtest():
        """Executa backtesting de estratégia"""
        try:
            data = request.get_json()
            
            # Criar engine de backtesting
            engine = AdvancedBacktestEngine(app.config)
            
            # Carregar dados
            symbols = data['symbols']
            start_date = datetime.fromisoformat(data['start_date'])
            end_date = datetime.fromisoformat(data['end_date'])
            
            success = engine.load_market_data(symbols, start_date, end_date)
            if not success:
                return jsonify({'error': 'Failed to load market data'}), 400
            
            # Executar backtesting (estratégia simples de exemplo)
            from backtesting_engine import simple_momentum_strategy
            
            metrics = engine.run_backtest(
                simple_momentum_strategy,
                start_date,
                end_date,
                initial_capital=data.get('initial_capital', 100000),
                **data.get('strategy_params', {})
            )
            
            # Converter métricas para dict
            metrics_dict = {
                'total_return': metrics.total_return,
                'annual_return': metrics.annual_return,
                'volatility': metrics.volatility,
                'sharpe_ratio': metrics.sharpe_ratio,
                'max_drawdown': metrics.max_drawdown,
                'total_trades': metrics.total_trades,
                'win_rate': metrics.win_rate
            }
            
            logger.info("Backtest completed", metrics=metrics_dict)
            return jsonify({'success': True, 'metrics': metrics_dict}), 200
            
        except Exception as e:
            logger.error("Backtest failed", error=str(e))
            return jsonify({'error': str(e)}), 400
    
    app.register_blueprint(backtest_bp)
    
    # Blueprint de gerenciamento de risco
    risk_bp = Blueprint('risk', __name__, url_prefix='/api/risk')
    
    @risk_bp.route('/portfolio/<portfolio_id>', methods=['GET'])
    @require_auth
    @require_verified_user
    def assess_portfolio_risk(portfolio_id: str):
        """Avalia risco do portfolio"""
        try:
            risk_metrics = app.risk_manager.assess_portfolio_risk(portfolio_id)
            alerts = app.risk_manager.check_risk_limits(portfolio_id, risk_metrics)
            
            # Converter para dict
            metrics_dict = {
                'var_95': risk_metrics.var_95,
                'var_99': risk_metrics.var_99,
                'volatility_1d': risk_metrics.volatility_1d,
                'max_drawdown': risk_metrics.max_drawdown,
                'current_drawdown': risk_metrics.current_drawdown,
                'concentration_ratio': risk_metrics.concentration_ratio,
                'liquidity_score': risk_metrics.liquidity_score,
                'sector_exposures': risk_metrics.sector_exposures
            }
            
            alerts_dict = [{
                'timestamp': alert.timestamp.isoformat(),
                'risk_type': alert.risk_type.value,
                'risk_level': alert.risk_level.value,
                'message': alert.message,
                'recommended_action': alert.recommended_action
            } for alert in alerts]
            
            logger.info("Risk assessment completed", portfolio_id=portfolio_id, alerts_count=len(alerts))
            return jsonify({
                'success': True,
                'risk_metrics': metrics_dict,
                'alerts': alerts_dict
            }), 200
            
        except Exception as e:
            logger.error("Risk assessment failed", portfolio_id=portfolio_id, error=str(e))
            return jsonify({'error': str(e)}), 400
    
    @risk_bp.route('/position-size', methods=['POST'])
    @require_auth
    @require_verified_user
    def get_position_size():
        """Recomenda tamanho de posição"""
        try:
            data = request.get_json()
            
            recommendation = app.risk_manager.get_position_size_recommendation(
                portfolio_id=data['portfolio_id'],
                symbol=data['symbol'],
                expected_return=data['expected_return'],
                confidence=data['confidence']
            )
            
            return jsonify({'success': True, 'recommendation': recommendation}), 200
            
        except Exception as e:
            logger.error("Position sizing failed", error=str(e))
            return jsonify({'error': str(e)}), 400
    
    app.register_blueprint(risk_bp)
    
    # Blueprint de sistema
    system_bp = Blueprint('system', __name__, url_prefix='/api/system')
    
    @system_bp.route('/health', methods=['GET'])
    def health_check():
        """Verifica saúde do sistema"""
        try:
            health_info = app.db_manager.check_connection_health()
            
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'database': health_info,
                'version': '2.0.0'
            }), 200
            
        except Exception as e:
            logger.error("Health check failed", error=str(e))
            return jsonify({
                'status': 'unhealthy',
                'error': str(e)
            }), 500
    
    @system_bp.route('/metrics', methods=['GET'])
    @require_auth
    @require_role(UserRole.ADMIN)
    def get_system_metrics():
        """Retorna métricas do sistema"""
        try:
            pool_info = app.db_manager.get_pool_info()
            db_stats = app.db_manager.get_database_stats()
            
            return jsonify({
                'success': True,
                'pool_info': pool_info,
                'database_stats': db_stats,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }), 200
            
        except Exception as e:
            logger.error("Metrics retrieval failed", error=str(e))
            return jsonify({'error': str(e)}), 500
    
    app.register_blueprint(system_bp)
    
    # Blueprint de gerenciamento de credenciais de trading
    credentials_bp = Blueprint('credentials', __name__, url_prefix='/api/credentials')
    
    @credentials_bp.route('/', methods=['GET'])
    @require_auth
    @require_verified_user
    def list_credentials():
        """Lista todas as credenciais de trading do usuário (sem chaves secretas)."""
        try:
            user_id = get_jwt_identity()
            credentials = app.credentials_manager.list_credentials(user_id)
            
            logger.info("Credentials listed", user_id=user_id, count=len(credentials))
            return jsonify({'success': True, 'credentials': credentials}), 200
            
        except Exception as e:
            logger.error("Failed to list credentials", user_id=user_id, error=str(e))
            return jsonify({'error': str(e)}), 400

    @credentials_bp.route('/', methods=['POST'])
    @require_auth
    @require_verified_user
    def add_or_update_credentials():
        """Adiciona ou atualiza credenciais de trading."""
        try:
            user_id = get_jwt_identity()
            data = request.get_json()
            
            required_fields = ['exchange', 'api_key', 'secret_key']
            if not all(field in data for field in required_fields):
                return jsonify({'error': 'Missing required fields: exchange, api_key, secret_key'}), 400
            
            result = app.credentials_manager.add_credentials(
                user_id=user_id,
                exchange=data['exchange'],
                api_key=data['api_key'],
                secret_key=data['secret_key'],
                passphrase=data.get('passphrase'),
                is_testnet=data.get('is_testnet', True)
            )
            
            logger.info("Credentials added/updated", user_id=user_id, exchange=data['exchange'])
            return jsonify({'success': True, 'credential': result}), 201
            
        except ValueError as e:
            logger.warning("Invalid credential data", user_id=user_id, error=str(e))
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            logger.error("Failed to add/update credentials", user_id=user_id, error=str(e))
            return jsonify({'error': str(e)}), 500

    @credentials_bp.route('/<key_id>', methods=['DELETE'])
    @require_auth
    @require_verified_user
    def delete_credentials(key_id: str):
        """Deleta uma credencial de trading."""
        try:
            user_id = get_jwt_identity()
            success = app.credentials_manager.delete_credentials(user_id, key_id)
            
            if success:
                logger.info("Credential deleted", user_id=user_id, key_id=key_id)
                return jsonify({'success': True, 'message': 'Credential deleted successfully'}), 200
            else:
                return jsonify({'success': False, 'message': 'Credential not found or unauthorized'}), 404
            
        except Exception as e:
            logger.error("Failed to delete credential", user_id=user_id, key_id=key_id, error=str(e))
            return jsonify({'error': str(e)}), 500
            
    app.register_blueprint(credentials_bp)

def register_error_handlers(app: Flask):
    """Registra handlers de erro"""
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error("Internal server error", error=str(error))
        return jsonify({'error': 'Internal server error'}), 500
    
    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return jsonify({'error': 'Rate limit exceeded'}), 429

def register_request_hooks(app: Flask):
    """Registra hooks de request"""
    
    @app.before_request
    def before_request():
        """Executado antes de cada request"""
        g.start_time = datetime.now(timezone.utc)
        
        # Log da requisição
        logger.info("Request started", 
                   method=request.method, 
                   path=request.path,
                   remote_addr=request.remote_addr)
    
    @app.after_request
    def after_request(response):
        """Executado após cada request"""
        duration = (datetime.now(timezone.utc) - g.start_time).total_seconds()
        
        logger.info("Request completed",
                   method=request.method,
                   path=request.path,
                   status_code=response.status_code,
                   duration_ms=round(duration * 1000, 2))
        
        return response

def register_socketio_events(socketio: SocketIO):
    """Registra eventos WebSocket"""
    
    @socketio.on('connect')
    def handle_connect():
        """Cliente conectado"""
        logger.info("WebSocket client connected", client_id=request.sid)
        emit('status', {'message': 'Connected to RoboTrader20Z'})
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Cliente desconectado"""
        logger.info("WebSocket client disconnected", client_id=request.sid)
    
    @socketio.on('subscribe_portfolio')
    def handle_portfolio_subscription(data):
        """Inscrever em atualizações de portfolio"""
        portfolio_id = data.get('portfolio_id')
        if portfolio_id:
            # Em produção, implementar lógica de subscrição
            emit('portfolio_subscribed', {'portfolio_id': portfolio_id})
            logger.info("Portfolio subscription", portfolio_id=portfolio_id, client_id=request.sid)

def run_app():
    """Executa a aplicação"""
    config_name = os.getenv('ENVIRONMENT', 'development')
    app = create_app(config_name)
    
    # Criar schema do banco se necessário
    if config_name == 'development':
        try:
            app.db_manager.create_database_schema()
            logger.info("Database schema created/updated")
        except Exception as e:
            logger.warning("Could not create database schema", error=str(e))
    
    # Executar aplicação
    host = '0.0.0.0'
    port = int(os.getenv('PORT', 5000))
    debug = config_name == 'development'
    
    logger.info("Starting RoboTrader20Z", host=host, port=port, debug=debug)
    
    app.socketio.run(
        app,
        host=host,
        port=port,
        debug=debug,
        use_reloader=debug,
        log_output=True
    )

if __name__ == '__main__':
    run_app()

