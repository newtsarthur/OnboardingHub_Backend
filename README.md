# Onboarding Hub API

> **Backend API para o Portal de Integração & Treinamento Interno (Onboarding Hub)** — API RESTful leve, rápida e bem documentada construída com **FastAPI**, projetada para rodar como **Serverless Function na Vercel**. Serve dados estruturados em JSON estáticos (`app/data/*.json`) para o **Frontend (OnboardingHub_Frontend)** e persiste feedback de usuários.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)](https://docs.pydantic.dev)
[![Vercel](https://img.shields.io/badge/Vercel-Serverless-000000?logo=vercel&logoColor=white)](https://vercel.com)
[![License](https://img.shields.io/badge/License-Internal-blue)](#-licença)

---

## 🎯 Visão Geral & Papel na Arquitetura

A **Onboarding Hub API** é o backbone de dados do Portal de Integração. Sua arquitetura é intencionalmente **leve e sem banco de dados pesado**:

- **Dados estáticos versionados**: Checklist, atalhos, trilhas e FAQs vivem em `app/data/*.json` — fáceis de manter por RH/Gestão via PRs no GitHub, sem necessidade de painel admin ou DB.
- **Persistência de feedback**: Endpoint `POST /api/v1/feedback` salva avaliações (1-5) com departamento e comentário opcional em `app/data/feedback.json` (ou `/tmp/feedback.json` na Vercel serverless read-only filesystem).
- **Serverless nativo**: `api/index.py` + `vercel.json` usam `@vercel/python` — cold starts rápidos, escala automática, custo zero para baixo tráfego.
- **CORS configurável**: `FRONTEND_URL` + `ALLOWED_ORIGINS` permitem integração segura com o repositório do Frontend.

### Fluxo de Dados

```
Frontend (React)          Backend (FastAPI)           Dados
    │                          │                       │
    ├── GET /api/v1/onboarding/overview ──────────►  │
    │                          │                       │
    │  ◄─── JSON consolidado ──── (checklist.json    │
    │      (checklist + shortcuts +  shortcuts.json  │
    │       tracks + faqs)        tracks.json        │
    │                          │        faqs.json)    │
    │                          │                       │
    ├── GET /api/v1/faqs?search=vpn ────────────►    │
    │                          │                       │
    │  ◄─── FAQs filtrados ─────── faqs.json          │
    │                          │                       │
    ├── POST /api/v1/feedback ──────────────────►    │
    │                          │        feedback.json  │
    │  ◄─── Confirmação ────────── (append + stats)   │
```

---

## 🛠️ Stack Tecnológica

| Tecnologia | Versão | Uso |
|------------|--------|-----|
| **Python** | 3.11+ | Runtime base |
| **FastAPI** | 0.115+ | Framework web assíncrono, OpenAPI automático |
| **Pydantic** | v2.10+ | Validação, serialização, Settings management |
| **Pydantic Settings** | 2.6+ | Configuração via `.env` com tipagem |
| **Uvicorn** | 0.32+ | ASGI server para desenvolvimento local |
| **Vercel Python** | `@vercel/python` | Adapter serverless para deploy na Vercel |
| **python-multipart** | 0.0.9+ | Suporte a `multipart/form-data` (feedback) |

---

## 📚 Documentação Completa dos Endpoints

> **Base URL Produção**: `https://seu-backend.vercel.app`  
> **Base URL Local**: `http://localhost:8000`  
> **Swagger UI**: `/docs` | **ReDoc**: `/redoc` | **OpenAPI JSON**: `/openapi.json`

### Health Checks

| Método | Rota | Descrição | Response |
|--------|------|-----------|----------|
| `GET` | `/` | Health check raiz (load balancer, Vercel health) | `HealthResponse` |
| `GET` | `/health` | Health check alias | `HealthResponse` |

**HealthResponse**:
```json
{
  "status": "ok",
  "version": "1.0.0",
  "timestamp": "2026-01-15T10:30:00Z",
  "service": "Onboarding Hub API"
}
```

---

### Onboarding Consolidado

| Método | Rota | Descrição | Response |
|--------|------|-----------|----------|
| `GET` | `/api/v1/onboarding/overview` | **Dados consolidados em uma chamada** — checklist, shortcuts, tracks e FAQs. Recomendado para carga inicial do Frontend (reduz round-trips). | `OnboardingOverviewResponse` |

**OnboardingOverviewResponse**:
```json
{
  "checklist": { "day_1": [...], "week_1": [...], "month_1": [...] },
  "shortcuts": { "shortcuts": [...] },
  "tracks": { "tracks": [...] },
  "faqs": { "faqs": [...] }
}
```

---

### Checklist

| Método | Rota | Descrição | Response |
|--------|------|-----------|----------|
| `GET` | `/api/v1/checklist` | Checklist completo agrupado por fase: `day_1`, `week_1`, `month_1`. Cada item tem `id`, `title`, `description`, `phase`, `estimated_minutes`, `required`. | `ChecklistResponse` |

---

### Shortcuts (Atalhos Operacionais)

| Método | Rota | Descrição | Response |
|--------|------|-----------|----------|
| `GET` | `/api/v1/shortcuts` | Lista de atalhos corporativos categorizados. Cada item: `id`, `name`, `description`, `url`, `category` (enum: `TI / Suporte`, `RH`, `Conduta / Compliance`, `Ferramentas`, `Comunicação`, `Outros`), `icon_name` (Lucide icon name). | `ShortcutsResponse` |

---

### Training Tracks (Trilhas de Capacitação)

| Método | Rota | Descrição | Response |
|--------|------|-----------|----------|
| `GET` | `/api/v1/tracks` | Trilhas completas com módulos e perguntas de verificação. Cada track: `id`, `title`, `description`, `target_audience`, `estimated_total_minutes`, `modules[]` (cada módulo com `id`, `title`, `content_markdown`, `estimated_minutes`, `verification_questions[]`). | `TracksResponse` |

---

### FAQs

| Método | Rota | Parâmetros | Descrição | Response |
|--------|------|------------|-----------|----------|
| `GET` | `/api/v1/faqs` | `search` (string, opcional) — busca em question, answer, tags<br>`category` (enum, opcional) — filtro por categoria | FAQs com busca full-text e filtro por categoria. Categorias: `Geral`, `TI / Sistemas`, `RH / Benefícios`, `Políticas / Conduta`, `Ferramentas`, `Segurança`. | `FAQsResponse` |

**Exemplos**:
```bash
# Busca por termo
curl "https://api.vercel.app/api/v1/faqs?search=vpn"

# Filtro por categoria (URL encoded)
curl "https://api.vercel.app/api/v1/faqs?category=TI%20%2F%20Sistemas"

# Combinado
curl "https://api.vercel.app/api/v1/faqs?search=senha&category=Seguran%C3%A7a"
```

---

### Feedback

| Método | Rota | Body / Params | Descrição | Response |
|--------|------|---------------|-----------|----------|
| `POST` | `/api/v1/feedback` | `FeedbackCreate` (JSON) | Enviar feedback: `rating` (1-5, obrigatório), `department` (string, obrigatório), `comment` (string, opcional, máx 2000 chars) | `FeedbackResponse` |
| `GET` | `/api/v1/feedback/stats` | — | Estatísticas agregadas: total, média, distribuição por rating, por departamento | `FeedbackStats` |

**FeedbackCreate**:
```json
{
  "rating": 5,
  "department": "Engenharia",
  "comment": "Ferramenta muito útil para onboarding! O checklist ajudou muito no primeiro dia."
}
```

**FeedbackResponse**:
```json
{
  "id": "fb-abc123def",
  "rating": 5,
  "department": "Engenharia",
  "comment": "Ferramenta muito útil para onboarding! ...",
  "submitted_at": "2026-01-15T10:30:00Z",
  "message": "Feedback recebido com sucesso!"
}
```

**FeedbackStats**:
```json
{
  "total_submissions": 42,
  "average_rating": 4.3,
  "rating_distribution": { "1": 1, "2": 2, "3": 5, "4": 12, "5": 22 },
  "by_department": { "Engenharia": 15, "RH": 8, "Vendas": 10, "Marketing": 9 }
}
```

**Exemplo curl**:
```bash
curl -X POST https://api.vercel.app/api/v1/feedback \
  -H "Content-Type: application/json" \
  -d '{"rating": 5, "department": "Engenharia", "comment": "Ótima ferramenta!"}'

curl https://api.vercel.app/api/v1/feedback/stats
```

---

## 📁 Estrutura de Pastas

```
backend/
├── api/
│   └── index.py                  # Entry point Vercel (create_app() → app = create_app())
├── app/
│   ├── __init__.py
│   ├── config.py                 # Settings via Pydantic Settings (BaseSettings, .env, cors_origins property)
│   ├── models/                   # Domain models (Pydantic v2)
│   │   ├── __init__.py
│   │   ├── checklist.py          # ChecklistItem, ChecklistPhase, ChecklistResponse
│   │   ├── shortcuts.py          # Shortcut, ShortcutCategory, ShortcutsResponse
│   │   ├── tracks.py             # TrackModule, VerificationQuestion, TrainingTrack, TracksResponse
│   │   ├── faqs.py               # FAQ, FAQCategory, FAQsResponse
│   │   └── feedback.py           # FeedbackCreate, FeedbackResponse, FeedbackStats
│   ├── schemas/
│   │   └── __init__.py           # Re-exports para contratos de API (facilita imports)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_loader.py        # DataLoader: carrega JSON -> Models (cache em memória, reload_all())
│   │   └── feedback_store.py     # FeedbackStore: persiste em JSON (fallback /tmp/ -> memória na Vercel)
│   ├── data/                     # Dados estáticos (fonte de verdade versionada)
│   │   ├── checklist.json        # 15 tarefas: Dia 1 (5), Semana 1 (5), Mês 1 (5)
│   │   ├── shortcuts.json        # 15 atalhos categorizados
│   │   ├── tracks.json           # 3 trilhas, 13 módulos, 26 perguntas de verificação
│   │   ├── faqs.json             # 15 FAQs com categoria, tags, ordem
│   │   └── feedback.json         # Gerado em runtime (ignorado no .gitignore)
│   └── api/v1/
│       ├── __init__.py           # create_api_router() agrega todas as rotas com prefix="/api/v1"
│       └── routes/               # Endpoints por domínio
│           ├── __init__.py
│           ├── health.py         # GET /, GET /health
│           ├── onboarding.py     # GET /onboarding/overview
│           ├── checklist.py      # GET /checklist
│           ├── shortcuts.py      # GET /shortcuts
│           ├── tracks.py         # GET /tracks
│           ├── faqs.py           # GET /faqs (?search, ?category)
│           └── feedback.py       # POST /feedback, GET /feedback/stats
├── vercel.json                   # Config deploy: builds[@vercel/python], routes[/* -> api/index.py]
├── requirements.txt              # Dependências pinned (fastapi, uvicorn, pydantic, pydantic-settings, python-multipart)
├── .env.example                  # Template de variáveis de ambiente
├── .gitignore                    # Ignora: __pycache__, .venv, .env*, *.pyc, dist, build, .vercel, .mypy_cache, .pytest_cache, feedback.json
└── README.md                     # Este arquivo
```

---

## 🚀 Como Rodar Localmente

### Pré-requisitos
- **Python 3.11+** (recomendado: 3.11 ou 3.12)
- **uv** (recomendado, mais rápido que pip) ou `pip` + `venv` padrão

### Instalação

```bash
# 1. Entre na pasta do backend
cd /home/batmantw/Downloads/scripts/OnboardingHub/backend

# 2. Crie ambiente virtual e ative
# Opção A: uv (recomendado)
uv venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows (PowerShell)

# Opção B: venv padrão
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

# 3. Instale dependências
# Com uv:
uv pip install -r requirements.txt
# Com pip:
pip install -r requirements.txt

# 4. Configure variáveis de ambiente
cp .env.example .env
# Edite .env se necessário (padrões já funcionam para dev local)

# 5. Execute o servidor de desenvolvimento
uvicorn api.index:app --reload --port 8000
```

A API estará disponível em:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## ⚙️ Configuração (Variáveis de Ambiente)

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `APP_NAME` | `"Onboarding Hub API"` | Nome da aplicação (aparece no `/health` e Swagger) |
| `APP_VERSION` | `"1.0.0"` | Versão da API (SemVer) |
| `DEBUG` | `false` | Modo debug (logs extras, stack traces no erro) |
| `FRONTEND_URL` | `"https://onboarding-hub-backend-one.vercel.app"` | **URL do Frontend para CORS** — **obrigatório configurar na Vercel** com a URL real do Frontend deployado |
| `ALLOWED_ORIGINS` | `["http://localhost:5173"]` | Origens adicionais permitidas (lista JSON ou CSV). Inclui localhost:5173 (Vite default) e localhost:3000 (Create React App) por conveniência. |
| `DATA_DIR` | `"app/data"` | Diretório dos arquivos JSON (relativo à raiz do projeto) |

### Como o CORS Funciona

Em `app/config.py`, a propriedade `cors_origins` combina automaticamente:

```python
@property
def cors_origins(self) -> List[str]:
    origins = self.allowed_origins.copy()  # ["http://localhost:5173", ...]
    if self.frontend_url:
        origins.append(self.frontend_url)  # Adiciona FRONTEND_URL
    return origins
```

**Resultado**: Em desenvolvimento local, `http://localhost:5173` (Vite) + `http://localhost:3000` (se adicionado em `ALLOWED_ORIGINS`) + `FRONTEND_URL` (produção) são permitidos.

> **Importante**: Configure `FRONTEND_URL` na Vercel **após** fazer deploy do Frontend, com a URL exata (ex: `https://onboarding-hub-frontend.vercel.app`). Domínios `*.vercel.app` são aceitos.

---

## 📦 Dados (app/data/)

Os arquivos JSON em `app/data/` são a **fonte de verdade versionada** — editados via PR, revisados por RH/Gestão, deployados automaticamente.

| Arquivo | Conteúdo | Estrutura Principal |
|---------|----------|---------------------|
| `checklist.json` | 15 tarefas de onboarding | Array de objetos: `id`, `title`, `description`, `phase` (`"Dia 1"`, `"Semana 1"`, `"Mês 1"`), `estimated_minutes`, `required` |
| `shortcuts.json` | 15 atalhos corporativos | Array: `id`, `name`, `description`, `url`, `category` (enum), `icon_name` (Lucide) |
| `tracks.json` | 3 trilhas, 13 módulos, 26 quizzes | Array de tracks: `id`, `title`, `description`, `target_audience`, `estimated_total_minutes`, `modules[]` (cada com `verification_questions[]`) |
| `faqs.json` | 15 FAQs categorizadas | Array: `id`, `question`, `answer` (Markdown), `category` (enum), `tags[]`, `order` |

### Atualizando Dados

1. Edite o arquivo JSON correspondente em `app/data/`
2. Commit + push → Vercel auto-deploy
3. **Nova instância serverless** carrega dados frescos automaticamente (cache invalida por nova instância)
4. Frontend recebe dados atualizados na próxima chamada (ou via `overview`)

> **Dica**: Para alterações frequentes, considere mover para um CMS headless ou banco de dados. Para onboarding (mudanças mensais/trimestrais), JSON versionado é ideal: zero infra, auditoria via Git, revisão por PR.

---

## 💾 Persistência de Feedback

O `FeedbackStore` (`app/services/feedback_store.py`) gerencia a persistência:

### Comportamento Local (Desenvolvimento)
- Escreve em `app/data/feedback.json` (arquivo JSON simples, array de objetos)
- Lê na inicialização, mantém em memória, persiste a cada `add_feedback()`

### Comportamento na Vercel (Serverless Read-Only Filesystem)
1. **Tenta** escrever em `app/data/feedback.json`
2. Se falhar com **EROFS** (Read-only file system) → usa **`/tmp/feedback.json`** (efêmero, persiste durante a vida da instância da função)
3. Se `/tmp` também falhar → opera **apenas em memória** (sem persistência entre invocações)

> **⚠️ Limitação Serverless**: Em produção na Vercel, o feedback persiste apenas durante o tempo de vida da instância da função (geralmente minutos a horas). Para persistência real em produção, **integre com banco de dados** (PostgreSQL via Neon/Supabase, DynamoDB, PlanetScale, etc.).

### Estrutura do feedback.json
```json
[
  {
    "id": "fb-abc123def",
    "rating": 5,
    "department": "Engenharia",
    "comment": "Ótima ferramenta!",
    "submitted_at": "2026-01-15T10:30:00Z"
  }
]
```

---

## 🚀 Deploy na Vercel & Configuração de CORS

### Pré-requisitos
- Conta na [Vercel](https://vercel.com)
- Repositório GitHub/GitLab/Bitbucket com o código do backend

### Deploy via Git (Recomendado — CI/CD Automático)

1. Acesse o **Dashboard da Vercel** → **"Add New..."** → **"Project"**
2. Importe o repositório **`OnboardingHub_Backend`**
3. **Configure Root Directory**: Se o repo for monorepo (frontend + backend), defina **Root Directory = `backend/`**. Se for repo dedicado, deixe vazio.
4. A Vercel detecta automaticamente: **Framework = Other**, **Build Command = (vazio)**, **Output Directory = (vazio)** — usa `vercel.json` com `@vercel/python`
5. **Environment Variables** (Settings → Environment Variables):
   ```
   FRONTEND_URL = https://onboarding-hub-frontend.vercel.app   # URL EXATA do Frontend deployado
   # Opcionais:
   # ALLOWED_ORIGINS = ["http://localhost:5173", "https://staging.exemplo.com"]
   # APP_NAME = "Onboarding Hub API"
   # APP_VERSION = "1.0.0"
   # DEBUG = false
   # DATA_DIR = app/data
   ```
6. Clique em **Deploy**

### Deploy via CLI

```bash
# Na pasta backend/
cd /home/batmantw/Downloads/scripts/OnboardingHub/backend

# Instale CLI
npm i -g vercel

# Login
vercel login

# Deploy preview
vercel

# Deploy produção
vercel --prod
```

### Configuração Vercel (`vercel.json`)

```json
{
  "version": 2,
  "builds": [
    { "src": "api/index.py", "use": "@vercel/python" }
  ],
  "routes": [
    { "src": "/(.*)", "dest": "api/index.py" }
  ]
}
```

- `builds`: Diz à Vercel para usar o builder Python (`@vercel/python`) para `api/index.py`
- `routes`: Roteia **todas** as requisições para `api/index.py` (FastAPI handleia roteamento interno)

### Ordem de Deploy Importante

1. **Deploy Backend primeiro** → anote a URL (ex: `https://onboarding-hub-backend.vercel.app`)
2. **Deploy Frontend** → configure `VITE_API_URL` = URL do Backend
3. **Atualize Backend** → configure `FRONTEND_URL` = URL do Frontend → redeploy Backend
4. **Valide CORS**: `curl -H "Origin: https://frontend.vercel.app" -v https://backend.vercel.app/health` → deve retornar `access-control-allow-origin: https://frontend.vercel.app`

---

## 🧪 Testes

```bash
# Instale dependências de teste
uv pip install pytest pytest-asyncio httpx

# Execute testes (se existirem)
pytest -v

# Ou teste manual via HTTPie/curl
http GET http://localhost:8000/health
http GET http://localhost:8000/api/v1/onboarding/overview
```

> **Nota**: O projeto não inclui testes automatizados por padrão. Para adicionar: crie `tests/` com `pytest.ini`, use `httpx.AsyncClient` para testar endpoints FastAPI, `TestClient` do `fastapi.testclient` para testes síncronos.

---

## 📚 Documentação da API (Automática)

FastAPI gera documentação OpenAPI 3.1 automaticamente:

| Interface | URL | Uso |
|-----------|-----|-----|
| **Swagger UI** | `/docs` | Testar endpoints interativamente, ver schemas, enviar requests |
| **ReDoc** | `/redoc` | Documentação de referência limpa, boa para compartilhar com stakeholders |
| **OpenAPI JSON** | `/openapi.json` | Spec bruta para gerar clientes (TypeScript, Python, Go), importar no Postman/Insomnia |

---

## 🔧 Desenvolvimento & Extensão

### Adicionar Novo Endpoint

1. **Model**: Crie em `app/models/novo_dominio.py` (Pydantic `BaseModel`)
2. **Rota**: Crie em `app/api/v1/routes/novo_dominio.py` (`APIRouter`, `Depends(get_data_loader)` ou `get_feedback_store`)
3. **Registre**: Importe e adicione em `app/api/v1/__init__.py` → `create_api_router()`
4. **Teste**: `uvicorn api.index:app --reload` → acesse `/docs`

### Exemplo: Novo Endpoint Simples

```python
# app/models/status.py
from pydantic import BaseModel

class StatusResponse(BaseModel):
    status: str = "operational"
    version: str

# app/api/v1/routes/status.py
from fastapi import APIRouter, Depends
from app.config import get_settings
from app.models.status import StatusResponse

router = APIRouter(tags=["Status"])

@router.get("/status", response_model=StatusResponse)
async def get_status(settings=Depends(get_settings)):
    return StatusResponse(version=settings.app_version)

# app/api/v1/__init__.py
from app.api.v1.routes import status
# ...
api_router.include_router(status.router, tags=["Status"])
```

### Recarregar Dados em Desenvolvimento

O `DataLoader` usa **cache em memória** (`_checklist_cache`, etc.):
- **Local**: Reinicie o servidor (`uvicorn --reload` recarrega módulos Python, mas cache persiste na instância)
- **Forçar reload**: Chame `data_loader.reload_all()` ou reinicie o processo
- **Vercel**: Cada nova instância serverless carrega dados frescos do filesystem (JSON lido na inicialização)

---

## 📄 Licença

**Uso Interno — Onboarding Hub Project**  
Código proprietário da empresa. Não redistribuir sem autorização.

---

## 🙋 Suporte & Contato

- **Issues Técnicos**: [GitHub Issues](https://github.com/SEU_USUARIO/OnboardingHub_Backend/issues)
- **Dúvidas de Conteúdo (RH/Gestão)**: onboarding@empresa.com.br
- **Slack Interno**: `#onboarding-hub` / `#platform-engineering`

---

> **Onboarding Hub API v1.0.0** — Backend leve, serverless, versionado para o Portal de Integração & Treinamento Interno.  
> *Feito para escalar com zero infra, manter dados em JSON versionado e integrar perfeitamente com o Frontend React na Vercel.*