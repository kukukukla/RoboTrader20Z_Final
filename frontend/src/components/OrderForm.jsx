import React, { useState } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "./ui/card";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { Label } from "./ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./ui/select";
import api from "../services/api";
import { useToast } from "./ui/use-toast";

const OrderForm = () => {
  const [symbol, setSymbol] = useState("PETR4");
  const [type, setType] = useState("MARKET");
  const [side, setSide] = useState("BUY");
  const [quantity, setQuantity] = useState(100);
  const [price, setPrice] = useState(""); // Apenas para ordens LIMIT
  const [isLoading, setIsLoading] = useState(false);
  const { toast } = useToast();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    const orderData = {
      symbol,
      type,
      side,
      quantity: parseInt(quantity),
      ...(type === "LIMIT" && { price: parseFloat(price) }),
    };

    try {
      const response = await api.post("/trading/order", orderData);
      toast({
        title: "Ordem Enviada com Sucesso",
        description: `Ordem ${side} de ${quantity} ${symbol} (${type}) enviada. ID: ${response.data.order_id}`,
        variant: "default",
      });
      // Limpar formulário ou redefinir estados
    } catch (error) {
      toast({
        title: "Erro ao Enviar Ordem",
        description: error.response?.data?.message || "Ocorreu um erro ao processar a ordem.",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card className="bg-gray-800 text-white border-gray-700">
      <CardHeader>
        <CardTitle className="text-xl">Nova Ordem de Trading</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="grid gap-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="grid gap-2">
              <Label htmlFor="side">Ação</Label>
              <Select value={side} onValueChange={setSide}>
                <SelectTrigger id="side" className="bg-gray-700 border-gray-600">
                  <SelectValue placeholder="Selecionar" />
                </SelectTrigger>
                <SelectContent className="bg-gray-800 text-white border-gray-700">
                  <SelectItem value="BUY">COMPRA</SelectItem>
                  <SelectItem value="SELL">VENDA</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="symbol">Ativo</Label>
              <Input
                id="symbol"
                value={symbol}
                onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                required
                className="bg-gray-700 border-gray-600"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="grid gap-2">
              <Label htmlFor="type">Tipo</Label>
              <Select value={type} onValueChange={setType}>
                <SelectTrigger id="type" className="bg-gray-700 border-gray-600">
                  <SelectValue placeholder="Selecionar" />
                </SelectTrigger>
                <SelectContent className="bg-gray-800 text-white border-gray-700">
                  <SelectItem value="MARKET">A MERCADO</SelectItem>
                  <SelectItem value="LIMIT">LIMITADA</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="quantity">Quantidade</Label>
              <Input
                id="quantity"
                type="number"
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                required
                min="1"
                className="bg-gray-700 border-gray-600"
              />
            </div>
          </div>

          {type === "LIMIT" && (
            <div className="grid gap-2">
              <Label htmlFor="price">Preço Limite</Label>
              <Input
                id="price"
                type="number"
                value={price}
                onChange={(e) => setPrice(e.target.value)}
                required
                step="0.01"
                className="bg-gray-700 border-gray-600"
              />
            </div>
          )}

          <Button type="submit" className={`w-full ${side === "BUY" ? "bg-green-600 hover:bg-green-700" : "bg-red-600 hover:bg-red-700"}`} disabled={isLoading}>
            {isLoading ? "Enviando..." : `Enviar Ordem de ${side === "BUY" ? "Compra" : "Venda"}`}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
};

export default OrderForm;
