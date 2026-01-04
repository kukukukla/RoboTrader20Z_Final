import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Alert, AlertDescription, AlertTitle } from '../components/ui/alert';
import { Loader2, Trash2, PlusCircle, CheckCircle, AlertTriangle, Key } from 'lucide-react';
import { apiService } from '../services/api';
import { useToast } from '../components/ui/use-toast';

const exchanges = [
  { value: 'binance', label: 'Binance' },
  { value: 'alpaca', label: 'Alpaca' },
  { value: 'interactive_brokers', label: 'Interactive Brokers' },
  { value: 'coinbase', label: 'Coinbase' },
  { value: 'kraken', label: 'Kraken' },
];

const CredentialManager = () => {
  const [credentials, setCredentials] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [form, setForm] = useState({
    exchange: '',
    apiKey: '',
    secretKey: '',
    passphrase: '',
    isTestnet: 'true',
  });
  const { toast } = useToast();

  const fetchCredentials = useCallback(async () => {
    setLoading(true);
    try {
      const response = await apiService.listCredentials();
      setCredentials(response.data.credentials);
    } catch (error) {
      toast({
        title: 'Erro ao carregar credenciais',
        description: error.response?.data?.error || 'Não foi possível carregar a lista de credenciais.',
        variant: 'destructive',
      });
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    fetchCredentials();
  }, [fetchCredentials]);

  const handleInputChange = (e) => {
    const { id, value } = e.target;
    setForm((prev) => ({ ...prev, [id]: value }));
  };

  const handleSelectChange = (id, value) => {
    setForm((prev) => ({ ...prev, [id]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    const dataToSend = {
      exchange: form.exchange,
      api_key: form.apiKey,
      secret_key: form.secretKey,
      passphrase: form.passphrase || undefined,
      is_testnet: form.isTestnet === 'true',
    };

    try {
      await apiService.addOrUpdateCredentials(dataToSend);
      toast({
        title: 'Sucesso',
        description: 'Credenciais salvas e criptografadas com sucesso.',
        variant: 'default',
      });
      setForm({ exchange: '', apiKey: '', secretKey: '', passphrase: '', isTestnet: 'true' });
      fetchCredentials();
    } catch (error) {
      toast({
        title: 'Erro ao salvar credenciais',
        description: error.response?.data?.error || 'Ocorreu um erro ao tentar salvar as credenciais.',
        variant: 'destructive',
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (keyId) => {
    if (!window.confirm('Tem certeza que deseja deletar esta credencial?')) return;

    try {
      await apiService.deleteCredentials(keyId);
      toast({
        title: 'Deletado',
        description: 'Credencial removida com sucesso.',
        variant: 'default',
      });
      fetchCredentials();
    } catch (error) {
      toast({
        title: 'Erro ao deletar',
        description: error.response?.data?.error || 'Não foi possível deletar a credencial.',
        variant: 'destructive',
      });
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-white flex items-center">
        <Key className="w-8 h-8 mr-3 text-blue-400" /> Gerenciamento de Credenciais de Trading
      </h1>
      <p className="text-gray-400">
        Adicione e gerencie suas chaves de API das corretoras. Suas chaves são armazenadas de forma segura e criptografada (Zero-Trust).
      </p>

      {/* Formulário de Adição/Atualização */}
      <Card className="bg-gray-800 border-gray-700 text-white">
        <CardHeader>
          <CardTitle className="text-xl">Adicionar/Atualizar Credenciais</CardTitle>
          <CardDescription className="text-gray-400">
            Insira as chaves de API. Elas serão criptografadas imediatamente após o envio.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="exchange">Corretora (Exchange)</Label>
                <Select onValueChange={(value) => handleSelectChange('exchange', value)} value={form.exchange} required>
                  <SelectTrigger id="exchange" className="bg-gray-700 border-gray-600">
                    <SelectValue placeholder="Selecione a Corretora" />
                  </SelectTrigger>
                  <SelectContent className="bg-gray-700 border-gray-600">
                    {exchanges.map((ex) => (
                      <SelectItem key={ex.value} value={ex.value}>
                        {ex.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="isTestnet">Ambiente</Label>
                <Select onValueChange={(value) => handleSelectChange('isTestnet', value)} value={form.isTestnet} required>
                  <SelectTrigger id="isTestnet" className="bg-gray-700 border-gray-600">
                    <SelectValue placeholder="Selecione o Ambiente" />
                  </SelectTrigger>
                  <SelectContent className="bg-gray-700 border-gray-600">
                    <SelectItem value="true">Testnet (Simulação)</SelectItem>
                    <SelectItem value="false">Produção (Real)</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="apiKey">API Key</Label>
              <Input
                id="apiKey"
                type="password"
                placeholder="Sua Chave de API"
                value={form.apiKey}
                onChange={handleInputChange}
                required
                className="bg-gray-700 border-gray-600"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="secretKey">Secret Key</Label>
              <Input
                id="secretKey"
                type="password"
                placeholder="Sua Chave Secreta"
                value={form.secretKey}
                onChange={handleInputChange}
                required
                className="bg-gray-700 border-gray-600"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="passphrase">Passphrase (Opcional)</Label>
              <Input
                id="passphrase"
                type="password"
                placeholder="Passphrase (se necessário pela corretora)"
                value={form.passphrase}
                onChange={handleInputChange}
                className="bg-gray-700 border-gray-600"
              />
            </div>
            <Button type="submit" className="w-full bg-blue-600 hover:bg-blue-700" disabled={isSubmitting || !form.exchange}>
              {isSubmitting ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <PlusCircle className="mr-2 h-4 w-4" />
              )}
              {isSubmitting ? 'Salvando...' : 'Salvar Credenciais'}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Lista de Credenciais */}
      <Card className="bg-gray-800 border-gray-700 text-white">
        <CardHeader>
          <CardTitle className="text-xl">Credenciais Ativas</CardTitle>
          <CardDescription className="text-gray-400">
            Apenas um "hint" da chave de API é exibido. As chaves completas são armazenadas criptografadas no backend.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex justify-center items-center h-32">
              <Loader2 className="h-8 w-8 animate-spin text-blue-400" />
            </div>
          ) : credentials.length === 0 ? (
            <Alert className="bg-gray-700 border-gray-600">
              <AlertTriangle className="h-4 w-4 text-yellow-400" />
              <AlertTitle>Nenhuma Credencial Encontrada</AlertTitle>
              <AlertDescription>
                Adicione suas chaves de API para começar a operar ou backtestar.
              </AlertDescription>
            </Alert>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="border-gray-700 hover:bg-gray-700">
                    <TableHead className="text-gray-300">Corretora</TableHead>
                    <TableHead className="text-gray-300">Ambiente</TableHead>
                    <TableHead className="text-gray-300">API Key Hint</TableHead>
                    <TableHead className="text-gray-300">Status</TableHead>
                    <TableHead className="text-gray-300">Último Uso</TableHead>
                    <TableHead className="text-gray-300">Ações</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {credentials.map((cred) => (
                    <TableRow key={cred.id} className="border-gray-700 hover:bg-gray-700">
                      <TableCell className="font-medium capitalize">{cred.exchange}</TableCell>
                      <TableCell>
                        <span className={`px-2 py-1 rounded-full text-xs font-semibold ${cred.is_testnet ? 'bg-yellow-900 text-yellow-300' : 'bg-green-900 text-green-300'}`}>
                          {cred.is_testnet ? 'Testnet' : 'Produção'}
                        </span>
                      </TableCell>
                      <TableCell className="font-mono text-sm">{cred.api_key_hint}</TableCell>
                      <TableCell>
                        {cred.is_active ? (
                          <CheckCircle className="h-5 w-5 text-green-500" title="Ativa" />
                        ) : (
                          <AlertTriangle className="h-5 w-5 text-red-500" title="Inativa" />
                        )}
                      </TableCell>
                      <TableCell className="text-sm text-gray-400">
                        {cred.last_used ? new Date(cred.last_used).toLocaleString() : 'Nunca'}
                      </TableCell>
                      <TableCell>
                        <Button variant="destructive" size="icon" onClick={() => handleDelete(cred.id)}>
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default CredentialManager;

