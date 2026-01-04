# RoboTrader20Z - Frontend (React + TypeScript)

Este diretório contém o código-fonte final e otimizado do frontend do sistema RoboTrader20Z, desenvolvido com React, TypeScript, Vite, Tailwind CSS e shadcn/ui.

## 🚀 Funcionalidades Implementadas

- **Arquitetura de Nível Empresarial:** Estrutura de projeto robusta com Contexts, Hooks e Services.
- **Autenticação Segura:** Fluxo completo de Login e Registro com `AuthContext` e `ProtectedRoute`.
- **UI/UX Profissional:** Tema Dark moderno com componentes `shadcn/ui` e `Tailwind CSS`.
- **Otimização de Performance:** Implementação de Lazy Loading (Code Splitting) para carregamento rápido das rotas.
- **Módulos Completos:** Dashboard, Bots, Strategies, News, Profile, OrderForm, RiskMetrics, BotAnalysis.
- **Comunicação em Tempo Real:** Hook `useWebSocket` integrado ao `TradingContext` para atualizações em tempo real.

## 🛠️ Instalação e Execução

Para rodar o frontend, siga os passos abaixo:

1.  **Pré-requisitos:** Certifique-se de ter o Node.js (v18+) e o pnpm instalados.
2.  **Navegue até o diretório:**
    ```bash
    cd /home/ubuntu/RoboTrader_Advanced/frontend
    ```
3.  **Instale as dependências:**
    ```bash
    pnpm install
    ```
4.  **Configure o Backend:**
    O frontend espera que o backend esteja rodando em `http://localhost:5000` (API REST) e `ws://localhost:5000/ws` (WebSocket). Certifique-se de que o backend (que está 100% completo no diretório `/home/ubuntu/RoboTrader_Advanced/backend`) esteja ativo.

5.  **Inicie o Servidor de Desenvolvimento:**
    ```bash
    pnpm run dev
    ```
    O servidor será iniciado em `http://localhost:5173`.

## 📦 Estrutura de Arquivos

- `src/App.jsx`: Configuração principal de rotas com Lazy Loading e `ProtectedRoute`.
- `src/contexts/`: `AuthContext.jsx` e `TradingContext.jsx` para gerenciamento de estado global.
- `src/hooks/useWebSocket.js`: Hook para conexão e tratamento de mensagens WebSocket.
- `src/pages/`: Todos os módulos da aplicação (Dashboard, Login, Strategies, etc.).
- `src/components/`: Componentes reutilizáveis, incluindo `Layout`, `Sidebar` e `Header`.
- `src/components/ui/`: Componentes do `shadcn/ui` customizados.
- `vite.config.js`: Configuração do Vite.
- `package.json`: Lista de dependências.

---
**Próximos Passos:**

1.  **Testar a Integração:** Inicie o backend e o frontend para testar o fluxo de login e a comunicação WebSocket.
2.  **Implementar Virtualização:** Para listas muito longas (ex: ordens e posições), considere adicionar virtualização (ex: `react-window` ou `react-virtualized`) para otimização extrema.
3.  **Configurar Variáveis de Ambiente:** Mover a URL da API e do WebSocket para um arquivo `.env` e configurar o Vite para lê-las.

