
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { AuthProvider } from "./contexts/AuthContext";
import { TradingProvider } from "./contexts/TradingContext";
import Layout from "./components/Layout.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import { Loader2 } from "lucide-react";
import React, { Suspense, lazy } from "react";

const Dashboard = lazy(() => import("./pages/Dashboard.jsx"));
const Strategies = lazy(() => import("./pages/Strategies.jsx"));
const Backtesting = lazy(() => import("./pages/Backtesting.jsx"));
const RiskManagement = lazy(() => import("./pages/RiskManagement.jsx"));
const Users = lazy(() => import("./pages/Users.jsx"));
const Alerts = lazy(() => import("./pages/Alerts.jsx"));
const Settings = lazy(() => import("./pages/Settings.jsx"));
const NotFound = lazy(() => import("./pages/NotFound.jsx"));
const Login = lazy(() => import("./pages/Login.jsx"));
const Register = lazy(() => import("./pages/Register.jsx"));
const Profile = lazy(() => import("./pages/Profile.jsx"));
const News = lazy(() => import("./pages/News.jsx"));
const Brokers = lazy(() => import("./pages/Brokers.jsx"));
const Bots = lazy(() => import("./pages/Bots.jsx"));
const CredentialManager = lazy(() => import("./pages/CredentialManager.jsx"));

const LoadingFallback = () => (
  <div className="flex items-center justify-center h-screen bg-gray-900 text-white text-xl">
    <Loader2 className="mr-2 h-6 w-6 animate-spin" /> Carregando Módulo...
  </div>
);

function App() {
  return (
    <AuthProvider>
      <TradingProvider>
        <BrowserRouter>
          <Routes>
            <Suspense fallback={<LoadingFallback />}>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route element={<ProtectedRoute />}>
              <Route path="/" element={<Layout />}>
                <Route index element={<Dashboard />} />
              <Route path="strategies" element={<Strategies />} />
              <Route path="backtesting" element={<Backtesting />} />
              <Route path="risk-management" element={<RiskManagement />} />
              <Route path="users" element={<Users />} />
              <Route path="alerts" element={<Alerts />} />
              <Route path="settings" element={<Settings />} />
              <Route path="profile" element={<Profile />} />
              <Route path="news" element={<News />} />
              <Route path="brokers" element={<Brokers />} />
              <Route path="bots" element={<Bots />} />
              <Route path="credentials" element={<CredentialManager />} />
            </Route>
            </Route>
            <Route path="*" element={<NotFound />} />
            </Suspense>
          </Routes>
        </BrowserRouter>
      </TradingProvider>
    </AuthProvider>
  );
}

export default App;


