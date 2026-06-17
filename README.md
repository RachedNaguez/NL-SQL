# NL-SQL

**NL-SQL** is a full-stack application that lets you chat with your database using natural language. Type questions in plain English — the system generates SQL queries, executes them, and returns results with natural language explanations. Built for teams who need fast, safe, governed access to their data without writing SQL.

## Why NL-SQL?

Most organizations have valuable data locked behind complex schemas. Business users, analysts, and managers can't always write SQL. NL-SQL bridges this gap: ask a question in your own language, get an answer from your database — instantly, safely, and with full audit trail.

**Key differentiators:**
- Multi-LLM support — switch between OpenAI, Claude, Gemini, Groq without code changes
- Row-level security — each user sees only their own data (e.g. customers see only their orders)
- Role-based access control — 4 roles with different permissions on different tables
- Bilingual interface — French and English
- Dark mode — toggle between light and dark themes
- Conversation history — browse, rename, and delete past conversations
- Production-ready — Docker deployment with nginx, health checks, auto-seeding

## Features

- **Natural Language to SQL** — ask questions in plain English, get accurate SQL queries
- **Multi-LLM Support** — OpenAI GPT-4o, Claude Sonnet, Gemini Flash, Groq Llama
- **Role-Based Access Control** — 4 roles: viewer, analyst, editor, admin
- **Row-Level Security** — users see only their own data (e.g. own orders)
- **Multi-Database** — SQLite, PostgreSQL, MySQL
- **Conversation History** — browse, rename, delete past sessions
- **Bilingual** — French and English UI
- **Dark Mode** — light/dark theme toggle
- **Dual Interface** — CLI for local dev, React UI for production
- **Safety Guards** — SQL injection prevention, query timeout, row limits, DDL blocking
- **Docker Ready** — one-command deployment with docker-compose

## Architecture

```
┌──────────────────┐        ┌──────────────────────────────────────────────┐
│                  │        │              Backend (FastAPI)                │
│   Frontend       │───────▶│                                              │
│   React + TS     │        │  ┌────────┐  ┌──────────┐  ┌─────────────┐  │
│   Tailwind CSS   │        │  │ Auth   │  │ SQL      │  │ LLM Factory │  │
│   Instrument Sans│        │  │ JWT    │─▶│ Agent    │─▶│ OpenAI      │  │
│                  │        │  │ Roles  │  │          │  │ Claude      │  │
│  ┌────────────┐  │        │  │ RLS    │  │ Executor │  │ Gemini      │  │
│  │ Login      │  │        │  │ i18n   │  │ Schema   │  │ Groq        │  │
│  │ Chat       │  │        │  └────────┘  └──────────┘  └─────────────┘  │
│  │ History    │  │        │                                              │
│  │ SQL + Table│  │        └──────────────────────────────────────────────┘
│  │ Dark Mode  │  │                           │
│  └────────────┘  │                      ┌────┴────┐
│                  │                      │   DB    │
└──────────────────┘                      │ SQLite  │
                                          │ Postgres│
                                          │ MySQL   │
                                          └─────────┘
```

## Quick Start

### Docker (Recommended)

```bash
# 1. Set your API key
echo "GROQ_API_KEY=gsk_your_key" > .env

# 2. Build and run
docker-compose up --build

# 3. Open browser
http://localhost
```

### Local Development

**Backend:**
```bash
cd backend
cp .env.example .env
# Edit .env → set your API key

uv sync
uv run nlsql chat              # CLI mode
# or
uv run uvicorn nlsql.api:app --reload  # API mode
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

## Configuration

Edit `backend/.env`:

```env
# LLM Provider: openai | claude | gemini | groq
LLM_PROVIDER=openai

# API Keys (set the one matching your provider)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AIza...
GROQ_API_KEY=gsk_...

# Database
DATABASE_URL=sqlite:///./data.db

# Safety
ALLOW_WRITE=false
QUERY_TIMEOUT=30
MAX_ROWS=1000

# Server
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=["http://localhost:5173"]
```

## Test Accounts

On first run (or Docker startup), these users are created:

| Username | Password | Role | Customer ID | Access |
|----------|----------|------|-------------|--------|
| admin | admin123 | admin | — | everything |
| alice | alice123 | viewer | 1 | products + customer 1 orders |
| bob | bob123 | viewer | 2 | products + customer 2 orders |
| analyst | analyst123 | analyst | — | read-only all tables |
| editor | editor123 | editor | — | read + write, no DDL |

## Authentication & Authorization

### Roles

| Role | SELECT | INSERT/UPDATE | DELETE | Schema View | DDL | Row Filter |
|------|--------|---------------|--------|-------------|-----|------------|
| viewer | yes | own data | own | no | no | yes |
| analyst | yes | no | no | yes | no | no |
| editor | yes | yes | no | yes | no | no |
| admin | yes | yes | yes | yes | yes | no |

### Row-Level Security (RLS)

Viewer role enforces row-level ownership:
- **products** — SELECT only, all rows visible
- **orders** — CRUD, but only rows where `customer_id = linked_customer`
- **order_items** — SELECT/INSERT/DELETE, only items from own orders

If a viewer has no customer linked, queries on restricted tables are blocked:
```
Error: Cannot query 'orders': no customer linked to your account.
       Ask admin to link you to a customer first.
```

### API Auth Flow

```
POST /api/auth/login  →  { username, password }  →  { access_token, role }
     ↓
Authorization: Bearer <token>
     ↓
GET /api/chat  →  role-based permissions applied  →  filtered schema + row rules
```

## CLI Commands

```bash
uv run nlsql chat                    # Start as viewer (default)
uv run nlsql chat --customer-id 1    # Start as viewer linked to customer 1
uv run nlsql chat --provider groq    # Use Groq LLM
```

**In-session commands:**

| Command | Description |
|---------|-------------|
| `login` | Authenticate (elevate role) |
| `logout` | Back to default viewer |
| `whoami` | Show current user, role, permissions |
| `roles` | Display all role permissions table |
| `link <id>` | Link current user to a customer |
| `quit` / `q` | Exit |

## API Endpoints

### Auth

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register` | Create new user | no |
| POST | `/api/auth/login` | Login, get JWT token | no |
| GET | `/api/auth/me` | Get current user info | token |
| GET | `/api/auth/users` | List all users | admin |

### Chat

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/chat` | Send message, get response | token |
| GET | `/api/sessions` | List user's sessions | token |
| GET | `/api/sessions/{id}` | Get session messages | token |
| PATCH | `/api/sessions/{id}` | Rename session | token |
| DELETE | `/api/sessions/{id}` | Delete session | token |

### Admin

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/admin/link` | Link user to customer | admin |
| GET | `/api/admin/link/{uid}` | Get user's customer link | admin |
| GET | `/api/admin/roles` | List all role configurations | admin |

### System

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/health` | Health check | no |
| GET | `/api/providers` | List available LLM providers | no |
| POST | `/api/connect` | Connect to DB, get schema | token |
| WS | `/ws/chat` | WebSocket chat (streaming) | no |

## Core Flow

```
User: "show me top 5 customers by revenue"
  │
  ▼
Auth: verify JWT → extract role + permissions + customer_id
  │
  ▼
Schema: introspect DB → filter tables by role (viewer sees products + orders only)
  │
  ▼
Prompt: inject schema + role rules + row filters into system prompt
  │
  ▼
LLM: generate SQL with explicit columns (not SELECT *) when JOINing
  │
  ▼
Validate: check action (SELECT) + table (customers) allowed for role
  │
  ▼
Execute: run SQL with timeout (30s) + row limit (1000)
  │
  ▼
Explain: LLM summarizes results in natural language
  │
  ▼
Response: { sql, columns, rows, answer }
```

## Safety Guards

| Guard | Default | Description |
|-------|---------|-------------|
| Read-only mode | on | Block INSERT/UPDATE/DELETE unless role allows |
| DDL blocking | on | Block DROP/TRUNCATE/ALTER/CREATE/GRANT/REVOKE |
| Query timeout | 30s | Kill long-running queries |
| Row limit | 1000 | Cap result rows (configurable via MAX_ROWS) |
| SQL injection | on | Parameterized queries only |
| Row-level security | on | Viewer sees only own data |
| Schema restriction | on | Viewer can't see DB structure |

## Project Structure

```
NL-SQL/
├── backend/
│   ├── src/nlsql/
│   │   ├── api.py            # FastAPI server + all endpoints
│   │   ├── auth.py           # JWT auth, password hashing, user model
│   │   ├── chat.py           # Session manager (per-user, with history)
│   │   ├── cli.py            # Typer CLI (interactive chat)
│   │   ├── config.py         # Settings (pydantic-settings)
│   │   ├── executor.py       # Safe SQL execution + validation
│   │   ├── llm.py            # Multi-provider LLM factory
│   │   ├── permissions.py    # Role configs, RLS, user-customer links
│   │   ├── prompts.py        # System prompt templates
│   │   ├── schema.py         # DB introspection → context
│   │   └── sql_agent.py      # NL→SQL core chain
│   ├── tests/                # 15 tests (executor, LLM, SQL agent)
│   ├── start.py              # Docker entrypoint (seeds data + users)
│   ├── seed_users.py         # Manual user seeding script
│   ├── pyproject.toml
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/client.ts     # Axios client with JWT interceptor
│   │   ├── components/
│   │   │   ├── ChatInput.tsx    # Message input with keyboard hints
│   │   │   ├── ChatWindow.tsx   # Main chat view + empty state
│   │   │   ├── LoginPage.tsx    # Auth login with test accounts
│   │   │   ├── MessageBubble.tsx # User/AI messages
│   │   │   ├── ProviderSelect.tsx # LLM picker (removed from sidebar)
│   │   │   ├── ResultTable.tsx  # Query results table
│   │   │   ├── Sidebar.tsx      # User info + conversation history
│   │   │   └── SqlBlock.tsx     # Syntax-highlighted SQL
│   │   ├── hooks/
│   │   │   ├── useAuth.ts      # Auth state (Zustand)
│   │   │   ├── useChat.ts      # Chat + history state (Zustand)
│   │   │   ├── useI18n.ts      # i18n state (FR/EN)
│   │   │   └── useTheme.ts     # Dark mode state
│   │   ├── i18n/               # Translation files (en.ts, fr.ts)
│   │   ├── types/index.ts      # TypeScript types
│   │   └── styles/globals.css  # Tailwind + custom properties
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── .gitignore
├── .dockerignore
├── .env.example
├── README.md
└── LICENSE
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.0 |
| LLM | LangChain (OpenAI/Claude/Gemini/Groq) |
| Auth | JWT (python-jose), bcrypt |
| Frontend | React 18, TypeScript, Vite |
| Styling | Tailwind CSS, Instrument Sans, JetBrains Mono |
| State | Zustand |
| i18n | Custom (EN/FR) |
| Syntax HL | highlight.js |
| Deploy | Docker, Docker Compose, nginx |

## Development

```bash
# Backend tests
cd backend && uv run pytest tests/ -v

# Backend lint
cd backend && uv run ruff check src/

# Frontend typecheck
cd frontend && npx tsc --noEmit

# Frontend build
cd frontend && npm run build

# Frontend dev
cd frontend && npm run dev
```

## License

MIT
