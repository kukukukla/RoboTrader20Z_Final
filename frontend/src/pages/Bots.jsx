import React, { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../components/ui/table";
import { Badge } from "../components/ui/badge";
import { Loader2, Zap, Play, Pause, Trash2 } from "lucide-react";
import api from "../services/api";
import { useToast } from "../components/ui/use-toast";

const Bots = () => {
  const [bots, setBots] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const { toast } = useToast();

  const fetchBots = async () => {
    setIsLoading(true);
    try {
      const response = await api.get("/trading/bots");
      setBots(response.data.bots);
    } catch (err) {
      setError("Falha ao carregar a lista de bots de trading.");
      console.error(err);
      // Dados mock para visualização em caso de falha
      setBots([
        { id: 1, name: "Alpha Scalper", strategy: "Mean Reversion", status: "RUNNING", pnl: 1250.75, daily_return: 0.015, risk_level: "HIGH" },
        { id: 2, name: "Trend Follower 01", strategy: "Momentum", status: "PAUSED", pnl: 890.20, daily_return: -0.005, risk_level: "MEDIUM" },
        { id: 3, name: "VaR Protector", strategy: "Risk Management", status: "RUNNING", pnl: 50.10, daily_return: 0.001, risk_level: "LOW" },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchBots();
  }, []);

  const handleAction = async (botId, action) => {
    try {
      await api.post(`/trading/bots/${botId}/${action}`);
      toast({
        title: "Sucesso",
        description: `Ação '${action}' executada no bot ID ${botId}.`,
        variant: "default",
      });
      fetchBots(); // Recarregar a lista de bots
    } catch (error) {
      toast({
        title: "Erro",
        description: `Falha ao executar a ação '${action}' no bot ID ${botId}.`,
        variant: "destructive",
      });
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case "RUNNING":
        return <Badge className="bg-green-500 hover:bg-green-600">Rodando</Badge>;
      case "PAUSED":
        return <Badge className="bg-yellow-500 hover:bg-yellow-600">Pausado</Badge>;
      case "STOPPED":
        return <Badge className="bg-red-500 hover:bg-red-600">Parado</Badge>;
      default:
        return <Badge variant="secondary">Desconhecido</Badge>;
    }
  };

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
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6 text-white flex items-center">
        <Zap className="mr-3 h-7 w-7 text-yellow-400" /> Módulo de Bots de Trading
      </h1>
      <Card className="bg-gray-800 text-white border-gray-700">
        <CardHeader>
          <CardTitle className="text-xl">Bots Ativos e Configurados</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex justify-center items-center h-32">
              <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
            </div>
          ) : error ? (
            <p className="text-red-500">{error}</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow className="border-gray-700">
                  <TableHead className="text-gray-400">Nome</TableHead>
                  <TableHead className="text-gray-400">Estratégia</TableHead>
                  <TableHead className="text-gray-400">Status</TableHead>
                  <TableHead className="text-right text-gray-400">PNL (Total)</TableHead>
                  <TableHead className="text-right text-gray-400">Retorno Diário</TableHead>
                  <TableHead className="text-right text-gray-400">Risco</TableHead>
                  <TableHead className="text-right text-gray-400">Ações</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {bots.map((bot) => (
                  <TableRow key={bot.id} className="border-gray-700">
                    <TableCell className="font-medium">{bot.name}</TableCell>
                    <TableCell>{bot.strategy}</TableCell>
                    <TableCell>{getStatusBadge(bot.status)}</TableCell>
                    <TableCell className={`text-right ${bot.pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>{formatCurrency(bot.pnl)}</TableCell>
                    <TableCell className={`text-right ${bot.daily_return >= 0 ? 'text-green-400' : 'text-red-400'}`}>{formatPercentage(bot.daily_return)}</TableCell>
                    <TableCell className="text-right">{bot.risk_level}</TableCell>
                    <TableCell className="text-right space-x-2">
                      {bot.status === "PAUSED" || bot.status === "STOPPED" ? (
                        <Button size="sm" variant="ghost" onClick={() => handleAction(bot.id, "start")} title="Iniciar Bot">
                          <Play className="h-4 w-4 text-green-500" />
                        </Button>
                      ) : (
                        <Button size="sm" variant="ghost" onClick={() => handleAction(bot.id, "pause")} title="Pausar Bot">
                          <Pause className="h-4 w-4 text-yellow-500" />
                        </Button>
                      )}
                      <Button size="sm" variant="ghost" onClick={() => handleAction(bot.id, "delete")} title="Excluir Bot">
                        <Trash2 className="h-4 w-4 text-red-500" />
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default Bots;
