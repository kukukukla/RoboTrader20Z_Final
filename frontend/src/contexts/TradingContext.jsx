
import { createContext, useContext, useState, useCallback } from "react";
import useWebSocket from "../hooks/useWebSocket";
import { api } from "../services/api";

const TradingContext = createContext();

export const TradingProvider = ({ children }) => {
  const [portfolio, setPortfolio] = useState(null);
  const [marketData, setMarketData] = useState({});
  const [orders, setOrders] = useState([]);

  const fetchPortfolio = useCallback(async () => {
    try {
      const response = await api.get("/portfolio");
      setPortfolio(response.data);
    } catch (error) {
      console.error("Erro ao buscar portfolio:", error);
    }
  }, []);

  const handleWebSocketMessage = useCallback((message) => {
    switch (message.type) {
      case "MARKET_DATA_UPDATE":
        setMarketData((prev) => ({
          ...prev,
          [message.symbol]: message.data,
        }));
        break;
      case "ORDER_UPDATE":
        setOrders((prev) => {
          const existing = prev.findIndex((order) => order.id === message.data.id);
          if (existing !== -1) {
            return prev.map((order, index) =>
              index === existing ? message.data : order
            );
          }
          return [message.data, ...prev];
        });
        break;
      case "PORTFOLIO_UPDATE":
        setPortfolio(message.data);
        break;
      default:
        console.log("Mensagem WebSocket desconhecida:", message);
    }
  }, []);

  const { isConnected, error: wsError, sendMessage } = useWebSocket(
    // URL do WebSocket, pode ser lida de um .env
    "ws://localhost:5000/ws",
    handleWebSocketMessage
  );

  return (
    <TradingContext.Provider
      value={{
        portfolio,
        marketData,
        orders,
        isConnected,
        wsError,
        sendMessage,
        fetchPortfolio,
      }}
    >
      {children}
    </TradingContext.Provider>
  );
};

export const useTrading = () => useContext(TradingContext);


