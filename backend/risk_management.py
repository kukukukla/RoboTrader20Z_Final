"""
RoboTrader20Z - Módulo de Gerenciamento de Risco
Implementa VaR (Value at Risk), Stress Testing e Controles Dinâmicos.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from scipy.stats import norm

logger = logging.getLogger(__name__)

class RiskManager:
    """Gerenciador de Risco com VaR, Stress Testing e Controles Dinâmicos."""
    
    def __init__(self):
        logger.info("Gerenciador de Risco inicializado.")

    def calculate_var(self, portfolio_returns: pd.Series, confidence_level: float = 0.99, method: str = 'historical') -> Dict[str, Any]:
        """
        Calcula o Value at Risk (VaR) para o portfólio.
        
        :param portfolio_returns: Série de retornos diários do portfólio.
        :param confidence_level: Nível de confiança (ex: 0.99 para 99%).
        :param method: Método de cálculo ('historical', 'parametric', 'monte_carlo').
        :return: Dicionário com o VaR e o método utilizado.
        """
        if portfolio_returns.empty:
            return {"error": "Retornos do portfólio vazios."}
        
        alpha = 1 - confidence_level
        
        if method == 'historical':
            # VaR Histórico: o pior retorno no percentil alfa
            var_value = portfolio_returns.quantile(alpha)
            
        elif method == 'parametric':
            # VaR Paramétrico (Assumindo distribuição normal)
            mean = portfolio_returns.mean()
            std = portfolio_returns.std()
            var_value = norm.ppf(alpha, mean, std)
            
        elif method == 'monte_carlo':
            # VaR Monte Carlo (Simulado)
            num_simulations = 1000
            simulated_returns = np.random.normal(portfolio_returns.mean(), portfolio_returns.std(), num_simulations)
            simulated_returns = pd.Series(simulated_returns)
            var_value = simulated_returns.quantile(alpha)
            
        else:
            return {"error": "Método de VaR não suportado."}
            
        return {
            "var_value": abs(var_value), # VaR é geralmente reportado como positivo
            "confidence_level": confidence_level,
            "method": method
        }

    def run_stress_test(self, portfolio_value: float, scenarios: Dict[str, float]) -> Dict[str, Any]:
        """
        Executa um teste de estresse no portfólio.
        
        :param portfolio_value: Valor atual do portfólio.
        :param scenarios: Dicionário de cenários (ex: {'2008_crisis': -0.30}).
        :return: Dicionário com os resultados do teste de estresse.
        """
        results = {}
        for scenario, impact in scenarios.items():
            loss = portfolio_value * abs(impact)
            final_value = portfolio_value * (1 + impact)
            results[scenario] = {
                "impact_pct": impact,
                "loss_value": loss,
                "final_value": final_value
            }
            
        return {"stress_test_results": results}

    def dynamic_risk_control(self, current_var: float, max_var_limit: float) -> Dict[str, Any]:
        """
        Implementa controle dinâmico de risco.
        
        :param current_var: VaR atual do portfólio.
        :param max_var_limit: Limite máximo de VaR permitido.
        :return: Dicionário com o status e ações recomendadas.
        """
        status = "OK"
        action = "Nenhuma ação necessária."
        
        if current_var > max_var_limit:
            status = "ALERTA CRÍTICO"
            action = f"O VaR ({current_var:.2f}) excedeu o limite ({max_var_limit:.2f}). Recomenda-se reduzir a exposição em {((current_var - max_var_limit) / current_var) * 100:.2f}%."
        elif current_var > max_var_limit * 0.8:
            status = "ALERTA"
            action = "O VaR está se aproximando do limite máximo. Considere reduzir a exposição."
            
        return {
            "status": status,
            "current_var": current_var,
            "max_var_limit": max_var_limit,
            "action_recommended": action
        }

def initialize_risk_manager() -> RiskManager:
    """Inicializa o gerenciador de risco."""
    return RiskManager()

def get_risk_manager() -> RiskManager:
    """Retorna a instância do gerenciador de risco."""
    from flask import current_app
    return current_app.risk_manager
