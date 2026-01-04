
import { createContext, useContext, useState, useEffect } from "react";
import { api } from "../services/api";
import { useNavigate } from "react-router-dom";

const AuthContext = createContext();

const TOKEN_KEY = "robo_trader_jwt";

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const token = localStorage.getItem(TOKEN_KEY);
    if (token) {
      // Em um ambiente de produção, esta função faria uma chamada para validar o token
      // e buscar os dados do usuário. Por enquanto, apenas simula a validação.
      const decodedUser = decodeToken(token);
      setUser(decodedUser);
    }
    setLoading(false);
  }, []);

  const decodeToken = (token) => {
    // Implementação simples de decodificação de token para fins de teste.
    // Em produção, use uma biblioteca como 'jwt-decode' ou valide no backend.
    try {
      const payload = JSON.parse(atob(token.split(".")[1]));
      return {
        id: payload.user_id,
        username: payload.username,
        email: payload.email,
        roles: payload.roles || ["user"],
      };
    } catch (error) {
      console.error("Erro ao decodificar token:", error);
      return null;
    }
  };

  const login = async (email, password) => {
    try {
      const response = await api.post("/auth/login", { email, password });
      const { access_token, user } = response.data;

      localStorage.setItem(TOKEN_KEY, access_token);
      api.defaults.headers.common["Authorization"] = `Bearer ${access_token}`;
      setUser(user);
      navigate("/dashboard");
      return user;
    } catch (error) {
      console.error("Erro no login:", error);
      throw error;
    }
  };

  const register = async (username, email, password) => {
    try {
      const response = await api.post("/auth/register", { username, email, password });
      // Após o registro, pode-se fazer login automaticamente ou redirecionar para a página de login
      return response.data;
    } catch (error) {
      console.error("Erro no registro:", error);
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem(TOKEN_KEY);
    delete api.defaults.headers.common["Authorization"];
    setUser(null);
    navigate("/login");
  };

  const isAuthenticated = !!user;

  return (
    <AuthContext.Provider value={{ user, isAuthenticated, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);


