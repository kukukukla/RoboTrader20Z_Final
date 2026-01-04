import React, { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "./ui/card";
import { Alert, AlertDescription, AlertTitle } from "./ui/alert";
import { Terminal, Loader2, Zap } from "lucide-react";
import api from "../services/api";

const BotAnalysis = () => {
  const [analysis, setAnalysis] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchAnalysis = async () => {
      try {
        const response = await api.get("/ai/analysis");
        setAnalysis(response.data);
      } catch (err) {
        setError("Falha ao carregar a análise do Bot de IA.");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchAnalysis();
  }, []);

  if (isLoading) {
    return (
      <Card className="bg-gray-800 text-white border-gray-700 col-span-full">
        <CardHeader>
          <CardTitle className="text-xl flex items-center">
            <Zap className="mr-2 h-5 w-5 text-yellow-400" /> Análise de Mercado por IA
          </CardTitle>
        </CardHeader>
        <CardContent className="flex justify-center items-center h-32">
          <Loader2 className="h-8 w-8 animate-spin text-yellow-500" />
          <span className="ml-2">Aguardando insights da IA...</span>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className="bg-gray-800 text-white border-gray-700 col-span-full">
        <CardHeader>
          <CardTitle className="text-xl flex items-center">
            <Zap className="mr-2 h-5 w-5 text-yellow-400" /> Análise de Mercado por IA
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Alert variant="destructive">
            <Terminal className="h-4 w-4" />
            <AlertTitle>Erro</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="bg-gray-800 text-white border-gray-700 col-span-full">
      <CardHeader>
        <CardTitle className="text-xl flex items-center">
          <Zap className="mr-2 h-5 w-5 text-yellow-400" /> Análise de Mercado por IA
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <Alert className="bg-gray-700 border-yellow-500">
            <AlertTitle className="text-yellow-400">Tendência Geral: {analysis.general_trend}</AlertTitle>
            <AlertDescription>{analysis.summary}</AlertDescription>
          </Alert>
          <h3 className="text-lg font-semibold text-gray-300">Recomendações de Ações:</h3>
          <ul className="list-disc list-inside ml-4 space-y-2">
            {analysis.recommendations.map((rec, index) => (
              <li key={index} className="text-sm">
                <span className={`font-bold ${rec.action === 'BUY' ? 'text-green-400' : rec.action === 'SELL' ? 'text-red-400' : 'text-yellow-400'}`}>{rec.action}:</span> {rec.symbol} - {rec.reason}
              </li>
            ))}
          </ul>
          <p className="text-xs text-gray-500 mt-4">
            Última atualização: {new Date(analysis.timestamp).toLocaleString()}
          </p>
        </div>
      </CardContent>
    </Card>
  );
};

export default BotAnalysis;
