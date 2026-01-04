import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para adicionar o token JWT
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Interceptor para lidar com a renovação de token (refresh token)
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // Se o erro for 401 (Unauthorized) e não for a requisição de refresh token
    if (error.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = localStorage.getItem('refreshToken');
        if (!refreshToken) {
          // Se não houver refresh token, redirecionar para login
          // (Em um ambiente React, isso seria feito pelo AuthContext)
          return Promise.reject(error);
        }
        
        // Tentar renovar o token
        const response = await axios.post(`${API_BASE_URL}/auth/refresh`, { refresh_token: refreshToken });
        const { access_token, refresh_token: newRefreshToken } = response.data;
        
        // Atualizar tokens no localStorage
        localStorage.setItem('accessToken', access_token);
        localStorage.setItem('refreshToken', newRefreshToken);
        
        // Tentar a requisição original novamente com o novo token
        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        return api(originalRequest);
        
      } catch (refreshError) {
        // Falha na renovação, forçar logout
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        // (Em um ambiente React, isso seria feito pelo AuthContext)
        return Promise.reject(refreshError);
      }
    }
    
    return Promise.reject(error);
  }
);

const apiService = {
  // Auth Endpoints
  login: (credentials) => api.post('/auth/login', credentials),
  register: (data) => api.post('/auth/register', data),
  logout: (tokens) => api.post('/auth/logout', tokens),
  
  // User Endpoints
  getProfile: () => api.get('/users/profile'),
  updateProfile: (data) => api.put('/users/profile', data),
  
  // AI Endpoints
  getPrediction: (symbol, type, confidence) => api.get(`/ai/predict/${symbol}`, { params: { type, confidence } }),
  trainModels: (symbol, startDate, endDate) => api.post(`/ai/train/${symbol}`, { start_date: startDate, end_date: endDate }),

  // Trading Credentials Endpoints
  listCredentials: () => api.get('/credentials'),
  addOrUpdateCredentials: (data) => api.post('/credentials', data),
  deleteCredentials: (keyId) => api.delete(`/credentials/${keyId}`),
  
  // Trading Endpoints (Exemplo)
  getPortfolio: (portfolioId) => api.get(`/trading/portfolio/${portfolioId}`),
  placeOrder: (orderData) => api.post('/trading/order', orderData),
  
  // System Endpoints
  healthCheck: () => api.get('/system/health'),
};

export { apiService, api };

