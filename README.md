
## Arquivo: `README.md` (na raiz `Loja_de_camiseta`)

Na pasta **Loja_de_camiseta** (onde ficam `camiseta_backend` e `camiseta_frontend`), crie ou substitua o arquivo `README.md` por este:

````markdown
# Loja de Camisetas – Chat Bot (FastAPI + React + Gemini)

Projeto de estudo: um **chat bot de loja de camisetas**.

O bot ajuda o cliente a escolher camisetas de tamanhos **P, M, G** nas cores **preta** e **branca**, consultando um pequeno estoque em SQLite.  
Ele usa um modelo LLM da **Gemini** para entender frases mais naturais, como:

> "Me vê uma camiseta branca grandona pra mim"

e traduz isso para tamanho + cor que o backend entende.

> ⚠️ Este projeto é focado em **desenvolvimento local** e estudo.  
> A ideia é ser clonado / forkado, não fazer deploy em produção.

---

## Estrutura do projeto

Monorepo com **backend** e **frontend**:

```text
Loja_de_camiseta/
  camiseta_backend/   # API FastAPI + SQLite + Gemini + pytest
  camiseta_frontend/  # React + Vite + TypeScript (interface de chat)
  .gitignore
  README.md
````

### Backend – `camiseta_backend`

* **Linguagem:** Python 3.12
* **Framework:** FastAPI
* **Banco:** SQLite (`camiseta_bot.db`)
* **ORM:** SQLAlchemy
* **Configuração:** pydantic-settings (carrega `.env`)
* **LLM:** Gemini (SDK `google-genai`)
* **Testes:** pytest
* **Padrão:** PEP 8 + docstrings simples

Responsabilidades principais:

* Expor o endpoint `POST /api/v1/chat`.
* Interpretar tamanho e cor (P/M/G, preta/branca).
* Consultar o estoque (P/M/G x preta/branca).
* Registrar histórico das conversas (`ChatMessage`).
* Integrar com a Gemini para extrair tamanho/cor de frases livres.
* Tratar CORS para permitir chamadas do frontend em `localhost:5173`.

### Frontend – `camiseta_frontend`

* **Build tool:** Vite
* **Stack:** React + TypeScript
* **UI:** chat simples com CSS (`src/index.css`)
* **Serviço de API:** `src/services/api.ts`
* **Componentes principais:**

  * `ChatWindow.tsx` – orquestra o chat (lista de mensagens + input).
  * `MessageBubble.tsx` – bolha de mensagem (bot x usuário).
  * `MessageInput.tsx` – campo de texto + botão enviar.

---

## Requisitos

* **Python** 3.12+
* **Poetry** (para gerenciar dependências do backend)
* **Node.js** 18+ (recomendado)
* **npm** (instalado junto com o Node)

---

## Como rodar o backend (FastAPI)

1. Abra um terminal e vá para a pasta do backend:

   ```bash
   cd camiseta_backend
   ```

2. Instale as dependências com o Poetry:

   ```bash
   poetry install
   ```

3. Crie um arquivo `.env` dentro de `camiseta_backend` (mesmo nível do `pyproject.toml`).
   Exemplo de conteúdo:

   ```env
   APP_NAME="Loja de Camiseta"
   ENV="development"
   DEBUG=true
   DATABASE_URL="sqlite:///./camiseta_bot.db"
   GEMINI_API_KEY="SUA_CHAVE_DA_GEMINI_AQUI"
   ```

   * Se você não quiser usar Gemini, pode deixar `GEMINI_API_KEY` vazio ou não definir.
   * Nesse caso, o bot continua funcionando, só fica menos “inteligente” na interpretação das frases.

4. Suba a API:

   ```bash
   poetry run uvicorn app.main:app --reload
   ```

5. Teste se está respondendo:

   * `GET http://127.0.0.1:8000/ping` → deve retornar:

     ```json
     { "message": "pong from camiseta bot" }
     ```

6. Acesse a documentação interativa (Swagger):

   * [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## Endpoints principais do backend

### `GET /ping`

Simples teste de vida:

```json
{ "message": "pong from camiseta bot" }
```

### `POST /api/v1/chat`

Corpo esperado:

```json
{
  "message": "Me vê uma camiseta branca grandona pra mim",
  "size": null,
  "color": null
}
```

* `message` → texto digitado pelo cliente.
* `size` → opcional (`"P" | "M" | "G" | null`).
* `color` → opcional (`"preta" | "branca" | null`).

Resposta (exemplo):

```json
{
  "reply": "Boa notícia! Temos camiseta G branca em estoque. 😄",
  "size": "G",
  "color": "branca",
  "in_stock": true
}
```

O backend:

1. Tenta extrair `size`/`color` usando a Gemini.
2. Se faltar algo, tenta reaproveitar o último tamanho/cor usado na conversa.
3. Se ainda assim estiver faltando:

   * Se não tem tamanho nem cor → explica que trabalha com preta/branca e pede P/M/G + cor.
   * Se só tem cor → elogia a cor e pede o tamanho.
   * Se só tem tamanho → pede a cor (preta ou branca).
4. Consulta o estoque e responde se tem ou não.

### Estoque padrão (seed)

Na subida da API, o estoque é inicializado assim:

* P preta → **COM** estoque
* P branca → **SEM** estoque (0 unidades)
* M preta / M branca → com estoque
* G preta / G branca → com estoque

---

## Testes do backend

Ainda dentro da pasta `camiseta_backend`:

```bash
poetry run pytest -q
```

Isso roda os testes de:

* Rotas /chat.
* Lógica de estoque.
* Situações de P branca sem estoque x P preta com estoque.

---

## Como rodar o frontend (React)

1. Abra outro terminal e vá para a pasta do frontend:

   ```bash
   cd camiseta_frontend
   ```

2. Instale as dependências:

   ```bash
   npm install
   ```

3. (Opcional) Crie um `.env` na raiz de `camiseta_frontend` se quiser configurar a URL da API:

   ```env
   VITE_API_BASE_URL="http://localhost:8000"
   ```

   Se você não criar esse `.env`, o frontend já assume `http://localhost:8000` como padrão.

4. Suba o frontend:

   ```bash
   npm run dev
   ```

5. Acesse a interface no navegador:

   * [http://localhost:5173](http://localhost:5173)

Você verá:

* Mensagens do **bot** alinhadas à esquerda.
* Mensagens do **usuário** alinhadas à direita.
* Caixa de texto + botão “Enviar” na parte de baixo.

---

## Comunicação frontend ↔ backend

No frontend, o arquivo `src/services/api.ts` cuida das chamadas:

* Ele monta um `POST` para `VITE_API_BASE_URL + /api/v1/chat`.
* Envia `{ message, size, color }`.
* Recebe `{ reply, size, color, in_stock }`.

No componente `ChatWindow`:

* A mensagem do usuário é adicionada à lista de mensagens.
* A função `sendChatMessage` é chamada.
* A resposta do bot é adicionada logo em seguida.

O backend usa CORS para permitir o acesso a partir de:

* `http://localhost:5173`
* `http://127.0.0.1:5173`

---

## Como o bot conversa (visão rápida)

### 1. “Small talk” (oi, olá, bom dia…)

Se a mensagem é só um cumprimento, sem falar de camiseta/tamanho/cor, o bot responde:

* Se apresenta (“sou o bot da loja de camisetas…”),
* Explica que trabalha com P/M/G e cores preta/branca,
* Convida o cliente a pedir algo.

### 2. Pedido incompleto

Exemplos:

* “Quero uma camiseta preta” → sabe a cor, pede só o tamanho.
* “Quero tamanho M” → sabe o tamanho, pede só a cor.
* “Vocês têm camiseta vermelha?” → vermelho não existe:

  * o bot explica que trabalha apenas com preta/branca,
  * e pede que o cliente escolha uma dessas.

### 3. Continuação de conversa

Exemplo de fluxo:

1. Cliente: “Me vê uma camiseta branca grandona pra mim”
   → Gemini entende G branca → consulta estoque → responde.

2. Cliente: “troca pra preta”
   → Gemini entende cor preta, o backend reaproveita tamanho G da última resposta → responde sobre G preta.

3. Cliente: “pode ser tamanho M então”
   → Gemini entende tamanho M, backend reaproveita cor preta → responde sobre M preta.

---

## Objetivo do projeto

Este projeto foi feito para:

* Treinar:

  * FastAPI + SQLAlchemy + pydantic-settings,
  * React + TypeScript + Vite,
  * integração com LLM (Gemini),
  * testes com pytest,
  * boas práticas básicas (separação de camadas, serviços, etc.).
* Servir como **base de estudo** para quem fizer fork:

  * código simples,
  * estrutura organizada,
  * documentação mínima para rodar localmente.

Sinta-se à vontade para:

* adaptar para outros produtos (ex: tênis, livros, etc.),
* expandir o estoque,
* criar telas adicionais no frontend,
* ou usar a mesma arquitetura em outros projetos.

```

---

### Explicando rapidinho em português bem simples

- Esse README é o **manual** pra qualquer pessoa que abrir o repo no GitHub.
- Ele explica:
  - o que o projeto faz,
  - onde está o backend e o frontend,
  - como rodar cada um na máquina,
  - como configurar `.env`,
  - como rodar os testes,
  - e um resumo de como o bot “pensa” na conversa.
- E **não fala mais de Docker** em lugar nenhum — é tudo via `poetry run` e `npm run dev`.

Se quiser, no próximo passo a gente pode:

- criar um `.env.example` pro backend e outro pro frontend,
- ou fazer uma checklist final do projeto (o que foi feito, o que seria “extra”).
::contentReference[oaicite:0]{index=0}
```