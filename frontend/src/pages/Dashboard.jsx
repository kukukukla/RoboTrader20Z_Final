import React, { useState, useEffect } from "react";
import { useAuth } from "../contexts/AuthContext";
import { useTrading } from "../contexts/TradingContext";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/card";
import { DollarSign, TrendingUp, Zap, Users } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import OrderForm from "../components/OrderForm";
import RiskMetrics from "../components/RiskMetrics";
import BotAnalysis from "../components/BotAnalysis";
import api from "../services/api";

const Dashboard = () => {
  const { user } = useAuth();
  const { portfolio, fetchPortfolio } = useTrading();
  const [performanceData, setPerformanceData] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchPerformance = async () => {
      setIsLoading(true);
      setError(null);
      try {
        // fetchPortfolio já é chamado no TradingContext, aqui focamos na performance
        const response = await api.get("/portfolio/performance");
        setPerformanceData(response.data.daily_returns);
      } catch (err) {
        console.error("Erro ao buscar dados de performance:", err);
        setError("Não foi possível carregar os dados de performance. Verifique a conexão com o backend.");
        setPerformanceData([]); // Limpar dados mock
      } finally {
        setIsLoading(false);
      }
    };
    
    fetchPortfolio();
    fetchPerformance();
  }, []);

  const formatCurrency = (value) => {
    return new Intl.NumberFormat("pt-BR", {
      style: "currency",
      currency: "BRL",
    }).format(value);
  };

  const formatPercentage = (value) => {
    return `${(value * 100).toFixed(2)}%`;
  };

  return (
    <div className="space-y-6 p-6">
      <h1 className="text-3xl font-bold text-white">Bem-vindo, {user?.username || "Trader"}!</h1>
      {error && (
        <div className="bg-red-900 text-white p-4 rounded-lg">
          <p className="font-bold">Erro:</p>
          <p>{error}</p>
        </div>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card className="bg-gray-800 text-white border-gray-700">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-gray-400">Saldo Total</CardTitle>
            <DollarSign className="h-4 w-4 text-green-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{isLoading ? "..." : formatCurrency(portfolio?.total_balance || 0)}</div>
            <p className="text-xs text-gray-400">{isLoading ? "Carregando..." : `+${(portfolio?.monthly_change || 0).toFixed(2)}% desde o mês passado`}</p>
          </CardContent>
        </Card>
        <Card className="bg-gray-800 text-white border-gray-700">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-gray-400">Retorno Diário</CardTitle>
            <TrendingUp className="h-4 w-4 text-blue-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-400">{isLoading ? "..." : formatPercentage(portfolio?.daily_return || 0)}</div>
            <p className="text-xs text-gray-400">{isLoading ? "Carregando..." : `+${(portfolio?.daily_change_pct || 0).toFixed(2)}% em relação ao dia anterior`}</p>},{find:
          </CardContent>
        </Card>
        <Card className="bg-gray-800 text-white border-gray-700">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-gray-400">Bots Ativos</CardTitle>
            <Zap className="h-4 w-4 text-yellow-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{isLoading ? "..." : portfolio?.active_bots || 0}</div>
            <p className="text-xs text-gray-400">{isLoading ? "Carregando..." : `${portfolio?.running_bots || 0} rodando em produção`}</p>},{find:
          </CardContent>
        </Card>
        <Card className="bg-gray-800 text-white border-gray-700">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-gray-400">Usuários Online</CardTitle>
            <Users className="h-4 w-4 text-purple-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{isLoading ? "..." : "N/A"}</div>
            <p className="text-xs text-gray-400">Dados em tempo real</p>},{find:
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <Card className="bg-gray-800 text-white border-gray-700">
            <CardHeader>
              <CardTitle className="text-xl">Gráfico de Performance do Portfolio</CardTitle>
            </CardHeader>
	            <CardContent className="h-[350px] flex items-center justify-center">
	              {isLoading ? (
	                <p className="text-gray-400">Carregando gráfico de performance...</p>
	              ) : performanceData.length === 0 ? (
	                <p className="text-gray-400">Nenhum dado de performance disponível.</p>
	              ) : (
	                <ResponsiveContainer width="100%" height="100%">
	                  <LineChart data={performanceData}>
	                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
	                    <XAxis dataKey="date" stroke="#9CA3AF" />
	                    <YAxis stroke="#9CA3AF" tickFormatter={(value) => formatCurrency(value)} />
	                    <Tooltip formatter={(value) => formatCurrency(value)} contentStyle={{ backgroundColor: '#1F2937', border: 'none' }} />
	                    <Line type="monotone" dataKey="value" stroke="#3B82F6" strokeWidth={2} dot={false} name="Valor do Portfolio" />
	                  </LineChart>
	                </ResponsiveContainer>
	              )}
	            </CardContent>
          </Card>
        </div>
        <OrderForm />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <RiskMetrics />
        </div>
        <BotAnalysis />
      </div>
    </div>
  );
};

export default Dashboard;
