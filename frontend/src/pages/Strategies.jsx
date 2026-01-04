import React, { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../components/ui/table";
import { Badge } from "../components/ui/badge";
import { Loader2, Zap, Settings, Play } from "lucide-react";
import api from "../services/api";
import { useToast } from "../components/ui/use-toast";

const Strategies = () => {
  const [strategies, setStrategies] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const { toast } = useToast();

  const fetchStrategies = async () => {
    setIsLoading(true);
    try {
      const response = await api.get("/trading/strategies");
      setStrategies(response.data.strategies);
    } catch (err) {
      setError("Falha ao carregar a lista de estratégias de trading.");
      console.error(err);
      // Dados mock para visualização em caso de falha
      setStrategies([
        { id: 1, name: "Mean Reversion Scalper", description: "Estratégia de alta frequência baseada na reversão à média.", risk: "HIGH", performance: "+15.2%", status: "Active" },
        { id: 2, name: "Long-Term Momentum", description: "Segue tendências de longo prazo com baixa frequência de trades.", risk: "MEDIUM", performance: "+8.5%", status: "Inactive" },
        { id: 3, name: "Arbitrage Bot", description: "Explora diferenças de preço entre diferentes exchanges.", risk: "LOW", performance: "+2.1%", status: "Active" },
        { id: 4, name: "AI Ensemble Model", description: "Estratégia preditiva usando modelos de IA (RF, XGB, LSTM).", risk: "HIGH", performance: "+25.7%", status: "Inactive" },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchStrategies();
  }, []);

  const handleActivate = async (strategyId) => {
    try {
      await api.post(`/trading/strategies/${strategyId}/activate`);
      toast({
        title: "Sucesso",
        description: `Estratégia ID ${strategyId} ativada com sucesso.`,
        variant: "default",
      });
      fetchStrategies(); // Recarregar a lista
    } catch (error) {
      toast({
        title: "Erro",
        description: `Falha ao ativar a estratégia ID ${strategyId}.`,
        variant: "destructive",
      });
    }
  };

  const getRiskBadge = (risk) => {
    switch (risk) {
      case "HIGH":
        return <Badge className="bg-red-500 hover:bg-red-600">Alto</Badge>;
      case "MEDIUM":
        return <Badge className="bg-yellow-500 hover:bg-yellow-600">Médio</Badge>;
      case "LOW":
        return <Badge className="bg-green-500 hover:bg-green-600">Baixo</Badge>;
      default:
        return <Badge variant="secondary">N/A</Badge>;
    }
  };

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6 text-white flex items-center">
        <Zap className="mr-3 h-7 w-7 text-yellow-400" /> Módulo de Estratégias de Trading
      </h1>
      <Card className="bg-gray-800 text-white border-gray-700">
        <CardHeader>
          <CardTitle className="text-xl">Estratégias Disponíveis</CardTitle>
          <CardDescription className="text-gray-400">
            Selecione e configure as estratégias que deseja utilizar em seus bots.
          </CardDescription>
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
                  <TableHead className="text-gray-400">Descrição</TableHead>
                  <TableHead className="text-gray-400">Risco</TableHead>
                  <TableHead className="text-right text-gray-400">Performance (Backtest)</TableHead>
                  <TableHead className="text-gray-400">Status</TableHead>
                  <TableHead className="text-right text-gray-400">Ações</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {strategies.map((strategy) => (
                  <TableRow key={strategy.id} className="border-gray-700">
                    <TableCell className="font-medium">{strategy.name}</TableCell>
                    <TableCell className="text-sm text-gray-400">{strategy.description}</TableCell>
                    <TableCell>{getRiskBadge(strategy.risk)}</TableCell>
                    <TableCell className={`text-right ${strategy.performance.startsWith('+') ? 'text-green-400' : 'text-red-400'}`}>{strategy.performance}</TableCell>
                    <TableCell>
                      <Badge variant={strategy.status === "Active" ? "default" : "outline"} className={strategy.status === "Active" ? "bg-green-600" : "bg-gray-600"}>
                        {strategy.status}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right space-x-2">
                      <Button size="sm" variant="outline" onClick={() => handleActivate(strategy.id)} disabled={strategy.status === "Active"}>
                        <Play className="h-4 w-4 mr-2" /> Ativar
                      </Button>
                      <Button size="sm" variant="ghost">
                        <Settings className="h-4 w-4" />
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

export default Strategies;
