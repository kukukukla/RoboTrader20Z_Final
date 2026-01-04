import React, { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { Loader2, Newspaper, ExternalLink } from "lucide-react";
import api from "../services/api";

const News = () => {
  const [news, setNews] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchNews = async () => {
      try {
        // Endpoint para buscar notícias de mercado
        const response = await api.get("/market/news");
        setNews(response.data.articles);
      } catch (err) {
        setError("Falha ao carregar notícias de mercado. Verifique a conexão com a API.");
        console.error(err);
        // Dados mock para visualização em caso de falha
        setNews([
          {
            id: 1,
            title: "Bolsas Globais em Alta Após Decisão do FED",
            summary: "O Federal Reserve manteve as taxas de juros, impulsionando o sentimento de risco nos mercados internacionais.",
            source: "Reuters",
            timestamp: new Date().toISOString(),
            url: "#",
          },
          {
            id: 2,
            title: "Petrobras Anuncia Novo Plano de Desinvestimento",
            summary: "A estatal planeja vender ativos de exploração e produção para focar em energias renováveis.",
            source: "Valor Econômico",
            timestamp: new Date(Date.now() - 3600000).toISOString(),
            url: "#",
          },
        ]);
      } finally {
        setIsLoading(false);
      }
    };
    fetchNews();
  }, []);

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-full p-6">
        <Loader2 className="h-10 w-10 animate-spin text-blue-500" />
        <span className="ml-4 text-white text-lg">Carregando notícias...</span>
      </div>
    );
  }

  if (error && news.length === 0) {
    return (
      <div className="p-6 text-white">
        <h1 className="text-3xl font-bold mb-6 flex items-center">
          <Newspaper className="mr-3 h-7 w-7" /> Notícias de Mercado
        </h1>
        <p className="text-red-500">{error}</p>
      </div>
    );
  }

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6 text-white flex items-center">
        <Newspaper className="mr-3 h-7 w-7" /> Notícias de Mercado
      </h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {news.map((article) => (
          <Card key={article.id} className="bg-gray-800 text-white border-gray-700 flex flex-col justify-between">
            <CardHeader>
              <CardTitle className="text-lg">{article.title}</CardTitle>
              <p className="text-sm text-gray-400">{article.source} - {new Date(article.timestamp).toLocaleTimeString()}</p>
            </CardHeader>
            <CardContent>
              <p className="text-gray-300 mb-4">{article.summary}</p>
              <Button asChild variant="outline" className="w-full bg-gray-700 hover:bg-gray-600 border-gray-600 text-blue-400">
                <a href={article.url} target="_blank" rel="noopener noreferrer">
                  Ler Mais <ExternalLink className="ml-2 h-4 w-4" />
                </a>
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

export default News;
