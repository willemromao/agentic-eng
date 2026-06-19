# FastAPI Agent

Projeto de aula para mostrar, de forma simples, como conectar:

- FastAPI
- LangGraph
- `ChatOpenAI` via `langchain-openai`
- PostgreSQL com `AsyncPostgresSaver`
- SSE com `StreamingResponse`
- Docker e Docker Compose

O endpoint do modelo é compatível com OpenAI e deve ser configurado com `base_url` e chave no `.env`.

## Arquitetura

1. `FastAPI` expõe `GET /health`, `POST /chat` e `GET /chat/stream`.
2. `ChatOpenAI` gera as respostas do agente.
3. `LangGraph` mantém o estado da conversa.
4. `AsyncPostgresSaver` salva checkpoints por `thread_id`.
5. `StreamingResponse` entrega tokens via SSE no modo streaming.

## Estrutura

- `app/core`: configuração da aplicação
- `app/api/routes`: rotas HTTP
- `app/schemas`: schemas Pydantic
- `app/services`: lógica do agente
- `app/graph.py`: grafo LangGraph

## Configuração

1. Copie o arquivo de exemplo:

```bash
cp .env.example .env
```

2. Ajuste as variáveis principais:

```env
OPENAI_BASE_URL=https://<seu-recurso>.openai.azure.com/openai/v1/
OPENAI_API_KEY=<sua-chave>
OPENAI_MODEL=<nome-do-modelo-ou-deployment>
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_agent
```

## Rodando localmente

Instale as dependências com `uv`:

```bash
uv sync
```

Suba o PostgreSQL com Docker Compose:

```bash
docker compose up postgres
```

Inicie a API:

```bash
uv run uvicorn app.main:app --reload
```

A documentação fica em:

- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

## Rodando com Docker

### Produção

```bash
docker compose up --build
```

### Desenvolvimento

```bash
docker compose -f docker-compose.yaml -f docker-compose.dev.yaml up --build
```

O arquivo `docker-compose.dev.yaml` sobrescreve o serviço `api` para usar `uvicorn --reload` e montar o código do host dentro do container.

## Health Check

```bash
curl http://localhost:8000/health
```

Exemplo de resposta:

```json
{
  "status": "ok",
  "service": "FastAPI Agent Didático"
}
```

## Chat Síncrono

Exemplo com `thread_id` fixo:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Explique FastAPI em uma frase","thread_id":"aula-001"}'
```

Exemplo sem `thread_id`:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Explique LangGraph em uma frase"}'
```

## Chat Streaming

```bash
curl -N "http://localhost:8000/chat/stream?message=Explique%20LangGraph&thread_id=aula-001"
```

O streaming usa SSE. Cada evento carrega partes da resposta e termina com um evento final.

## Exemplo de payload

```json
{
  "message": "Explique FastAPI em uma frase",
  "thread_id": "aula-001"
}
```

## Como os checkpoints funcionam

- O `thread_id` identifica a conversa.
- Cada chamada reutiliza o estado salvo no PostgreSQL.
- O grafo é compilado com `AsyncPostgresSaver` durante a inicialização da aplicação.

Para inspecionar os dados:

```bash
docker compose exec postgres psql -U postgres -d fastapi_agent
```

No `psql`, liste as tabelas e consulte os checkpoints:

```sql
\dt
SELECT * FROM checkpoints ORDER BY checkpoint_id DESC LIMIT 5;
```

Se a versão do saver criar tabelas auxiliares diferentes, use `\dt` para confirmar os nomes exatos.

## Diferença entre execução normal e streaming

- `POST /chat` retorna a resposta completa de uma vez.
- `GET /chat/stream` envia a resposta em partes via SSE.

