import React, { useState, useEffect } from "react";
import { useAuth } from "../contexts/AuthContext";
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Loader2, User, Save, Lock } from "lucide-react";
import api from "../services/api";
import { useToast } from "../components/ui/use-toast";

const Profile = () => {
  const { user, logout } = useAuth();
  const [username, setUsername] = useState(user?.username || "");
  const [email, setEmail] = useState(user?.email || "");
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    if (user) {
      setUsername(user.username);
      setEmail(user.email);
    }
  }, [user]);

  const handleProfileUpdate = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      // Em um projeto real, a atualização do usuário seria feita aqui
      // const response = await api.put("/user/profile", { username, email });
      // setUser(response.data.user);
      toast({
        title: "Sucesso",
        description: "Perfil atualizado com sucesso (Simulado).",
        variant: "default",
      });
    } catch (error) {
      toast({
        title: "Erro",
        description: error.response?.data?.message || "Falha ao atualizar o perfil.",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handlePasswordUpdate = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      // Em um projeto real, a atualização da senha seria feita aqui
      // await api.put("/user/password", { old_password: oldPassword, new_password: newPassword });
      toast({
        title: "Sucesso",
        description: "Senha atualizada com sucesso (Simulado).",
        variant: "default",
      });
      setOldPassword("");
      setNewPassword("");
    } catch (error) {
      toast({
        title: "Erro",
        description: error.response?.data?.message || "Falha ao atualizar a senha.",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  if (!user) {
    return (
      <div className="flex justify-center items-center h-full p-6">
        <Loader2 className="h-10 w-10 animate-spin text-blue-500" />
        <span className="ml-4 text-white text-lg">Carregando dados do usuário...</span>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-3xl font-bold text-white flex items-center">
        <User className="mr-3 h-7 w-7" /> Gerenciamento de Perfil
      </h1>

      <Card className="bg-gray-800 text-white border-gray-700">
        <CardHeader>
          <CardTitle className="text-xl">Informações do Usuário</CardTitle>
          <CardDescription className="text-gray-400">
            Atualize seu nome de usuário e endereço de e-mail.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleProfileUpdate} className="grid gap-4">
            <div className="grid gap-2">
              <Label htmlFor="username">Nome de Usuário</Label>
              <Input
                id="username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="bg-gray-700 border-gray-600 text-white"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="bg-gray-700 border-gray-600 text-white"
              />
            </div>
            <Button type="submit" className="w-full bg-blue-600 hover:bg-blue-700" disabled={isLoading}>
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Salvando...
                </>
              ) : (
                <>
                  <Save className="mr-2 h-4 w-4" /> Salvar Alterações
                </>
              )}
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card className="bg-gray-800 text-white border-gray-700">
        <CardHeader>
          <CardTitle className="text-xl">Alterar Senha</CardTitle>
          <CardDescription className="text-gray-400">
            Use uma senha forte e única para proteger sua conta.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handlePasswordUpdate} className="grid gap-4">
            <div className="grid gap-2">
              <Label htmlFor="oldPassword">Senha Atual</Label>
              <Input
                id="oldPassword"
                type="password"
                value={oldPassword}
                onChange={(e) => setOldPassword(e.target.value)}
                required
                className="bg-gray-700 border-gray-600 text-white"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="newPassword">Nova Senha</Label>
              <Input
                id="newPassword"
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
                className="bg-gray-700 border-gray-600 text-white"
              />
            </div>
            <Button type="submit" className="w-full bg-red-600 hover:bg-red-700" disabled={isLoading}>
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Atualizando...
                </>
              ) : (
                <>
                  <Lock className="mr-2 h-4 w-4" /> Alterar Senha
                </>
              )}
            </Button>
          </form>
        </CardContent>
      </Card>

      <div className="pt-4">
        <Button onClick={logout} variant="destructive" className="w-full">
          Sair
        </Button>
      </div>
    </div>
  );
};

export default Profile;
