import React, { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "./ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./ui/table";
import api from "../services/api";
import { Loader2 } from "lucide-react";

const RiskMetrics = () => {
  const [metrics, setMetrics] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const response = await api.get("/risk/metrics");
        setMetrics(response.data);
      } catch (err) {
        setError("Falha ao carregar métricas de risco.");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchMetrics();
  }, []);

  if (isLoading) {
    return (
      <Card className="bg-gray-800 text-white border-gray-700">
        <CardHeader>
          <CardTitle className="text-xl">Métricas de Risco (VaR)</CardTitle>
        </CardHeader>
        <CardContent className="flex justify-center items-center h-32">
          <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="bg-gray-800 text-white border-gray-700">
        <CardHeader>
          <CardTitle className="text-xl">Métricas de Risco (VaR)</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-red-500">{error}</p>
        </CardContent>
      </Card>
    );
  }

  const formatCurrency = (value) => {
    return new Intl.NumberFormat("pt-BR", {
      style: "currency",
      currency: "BRL",
    }).format(value);
  };

  return (
    <Card className="bg-gray-800 text-white border-gray-700">
      <CardHeader>
        <CardTitle className="text-xl">Métricas de Risco (VaR)</CardTitle>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow className="border-gray-700">
              <TableHead className="text-gray-400">Métrica</TableHead>
              <TableHead className="text-right text-gray-400">Valor</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            <TableRow className="border-gray-700">
              <TableCell className="font-medium">VaR Histórico (99%)</TableCell>
              <TableCell className="text-right text-red-400">{formatCurrency(metrics.historical_var_99)}</TableCell>
            </TableRow>
            <TableRow className="border-gray-700">
              <TableCell className="font-medium">VaR Paramétrico (99%)</TableCell>
              <TableCell className="text-right text-red-400">{formatCurrency(metrics.parametric_var_99)}</TableCell>
            </TableRow>
            <TableRow className="border-gray-700">
              <TableCell className="font-medium">VaR Monte Carlo (99%)</TableCell>
              <TableCell className="text-right text-red-400">{formatCurrency(metrics.monte_carlo_var_99)}</TableCell>
            </TableRow>
            <TableRow className="border-gray-700">
              <TableCell className="font-medium">Perda Máxima (Stress Test)</TableCell>
              <TableCell className="text-right text-red-500 font-bold">{formatCurrency(metrics.stress_test_max_loss)}</TableCell>
            </TableRow>
            <TableRow className="border-gray-700">
              <TableCell className="font-medium">Risco de Liquidez</TableCell>
              <TableCell className="text-right">{metrics.liquidity_risk_score.toFixed(2)}</TableCell>
            </TableRow>
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  );
};

export default RiskMetrics;
