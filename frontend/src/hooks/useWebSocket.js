import { useState, useEffect, useRef, useCallback } from "react";

const useWebSocket = (url, onMessageCallback) => {
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState(null);
  const ws = useRef(null);
  const onMessageRef = useRef(onMessageCallback);

  // Atualiza a referência da callback sempre que ela muda
  useEffect(() => {
    onMessageRef.current = onMessageCallback;
  }, [onMessageCallback]);

  const connect = useCallback(() => {
    if (ws.current && ws.current.readyState === WebSocket.OPEN) {
      return;
    }

    // Assume que o backend Flask-SocketIO está em ws://localhost:5000/ws
    // Em produção, use o endereço do servidor
    const socketUrl = url || "ws://localhost:5000/ws";
    ws.current = new WebSocket(socketUrl);

    ws.current.onopen = () => {
      console.log("WebSocket conectado.");
      setIsConnected(true);
      setError(null);
    };

    ws.current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessageRef.current(data);
      } catch (e) {
        console.error("Erro ao parsear mensagem WebSocket:", e);
      }
    };

    ws.current.onclose = (event) => {
      console.log("WebSocket desconectado:", event.code, event.reason);
      setIsConnected(false);
      // Tenta reconectar após 3 segundos
      setTimeout(connect, 3000);
    };

    ws.current.onerror = (err) => {
      console.error("Erro WebSocket:", err);
      setError("Erro na conexão WebSocket.");
      ws.current.close();
    };
  }, [url]);

  useEffect(() => {
    connect();

    return () => {
      if (ws.current) {
        ws.current.close();
      }
    };
  }, [connect]);

  const sendMessage = useCallback((message) => {
    if (ws.current && ws.current.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(message));
    } else {
      console.warn("WebSocket não está aberto. Mensagem não enviada:", message);
    }
  }, []);

  return { isConnected, error, sendMessage };
};

export default useWebSocket;
