# MboaGov Fiscal 🇨🇲

> **An AI-native conversational eGov assistant** that demystifies, simplifies, and centralises tax management for Cameroonian taxpayers — individuals, SMEs, craftsmen, and micro-enterprises.

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react)](https://react.dev)
[![Ollama](https://img.shields.io/badge/LLM-Llama%203.2%20(Ollama)-blueviolet)](https://ollama.com)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql)](https://www.postgresql.org)
[![MCP](https://img.shields.io/badge/Protocol-MCP-orange)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Backend Setup](#backend-setup)
  - [LLM Setup (Ollama)](#llm-setup-ollama)
  - [Frontend Setup](#frontend-setup)
- [API Reference](#api-reference)
- [MCP Tools Catalogue](#mcp-tools-catalogue)
- [Cache-Aside Strategy](#cache-aside-strategy)
- [LLM Strategy & Model Choice](#llm-strategy--model-choice)
- [Data Pipeline](#data-pipeline)
- [Security & Compliance](#security--compliance)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Rather than navigating complex government websites, users interact in **natural language** (French, English, or local expressions) with an intelligent agent. The agent leverages the **Model Context Protocol (MCP)** to fetch real, verified data from Cameroonian tax authorities in real time, while strict data schemas protect against AI hallucinations.

```
User (chat)  ──►  React Frontend  ──►  FastAPI MCP Server  ──►  DGI Cameroon
                                              │
                                         Ollama (Llama 3.2)
                                              │
                                         PostgreSQL (cache)
```

---

## Key Features

### What users can do

| Action | Example prompt | What happens |
|---|---|---|
| **Verify taxpayer compliance** | *"Check if NIU M0123…X is compliant."* | Agent calls DGI portal, validates the entity's legal existence |
| **Simulate taxes in real time** | *"I'm an artisan in Yaoundé, CA = 4,500,000 FCFA this quarter — how much do I owe?"* | Local tax engine calculates dues based on the Code Général des Impôts |
| **Consult fiscal deadlines** | *"Remind me of the VAT deadlines this month."* | Agent extracts the official calendar and lists priority actions |
| **Get step-by-step admin guides** | *"What documents do I need for my DGI registration certificate?"* | Agent retrieves the official procedure guide and returns a structured checklist |

### What users see

- **Intelligent chat timeline** — agent responses include rich visual components (cards, tables, bullet lists), not plain text.
- **Fiscal status badge** — a green `ACTIVE` / red `INACTIVE` component when verifying a NIU.
- **Tax summary card** — clean breakdown of taxable base, applicable rate, amount in FCFA, and payment deadline.
- **Interactive deadline calendar** — upcoming Cameroonian fiscal deadlines displayed as a timeline widget.
- **Tool execution indicator** — a subtle animation shows *"Fetching data from DGI Cameroon portal…"*, building trust that the AI is retrieving real information.

---

## Architecture

### Backend layers

```
┌─────────────────────────────────────────────────────────┐
│  S1 · FastAPI MCP Server  (app/main.py)                 │
├─────────────────────────────────────────────────────────┤
│  S2 · API Layer  (/mcp/tools · /mcp/tools/execute/{n})  │
├─────────────────────────────────────────────────────────┤
│  S3 · Tool Registry  (registry.py)                      │
│       Maps tool names → service functions               │
├─────────────────────────────────────────────────────────┤
│  S4 · Service Layer  (service pipeline)                 │
│       TaxpayerService → TaxService → FiscalDataManager  │
├────────────────────┬────────────────────────────────────┤
│  S5 · Data         │  S6 · Persistence Layer            │
│  Collection        │  SQLAlchemy Async Session           │
│  DGICollector      │  taxpayers · tax_obligations        │
│  httpx + BS4       │  procedure_guides                   │
├────────────────────┴────────────────────────────────────┤
│  S7 · External System (DGI Cameroon)                    │
│       impots.cm / fiscalis.dgi.cm  (dashed boundary)    │
└─────────────────────────────────────────────────────────┘
```

### Development methodology: Backend-First (API-First)

Rather than developing frontend and backend in parallel — a frequent source of data model drift and interface contract divergence — this project follows a strict **Backend-First** approach:

1. The FastAPI MCP service layer is developed, isolated, and tested first.
2. The React frontend is then built as a **pure consumer** of typed MCP schemas.
3. This guarantees a stable, business-aligned UI with no surprise breaking changes.

---

## Tech Stack

| Layer | Technology | Justification |
|---|---|---|
| Backend API | Python 3.12 + FastAPI | Native async, strong typing via Pydantic, ideal for MCP webhooks |
| ORM / Migrations | SQLAlchemy 2.0 async + Alembic | Async-native, versioned migrations |
| Database | PostgreSQL 16 | Robust relational modelling, materialised views |
| Cache / Queue | Redis 7 + Celery 5 | Async task queue for DGI scraping jobs |
| LLM runtime | Ollama (Llama 3.2 1B instruct q4_K_M) | 100% local, sovereign, zero data exfiltration |
| Frontend dashboard | React + Next.js 14 | SSR/ISR, App Router, shadcn/ui components |
| DGI scraper | httpx + BeautifulSoup 4 | Async HTTP requests + HTML parsing with retry logic |
| Deployment (dev) | Docker Compose | Reproducible local environment |

---

## Project Structure

```
mbgov-fiscal/
├── apps/
│   ├── mcp-server/              # FastAPI backend
│   │   ├── app/
│   │   │   ├── api/v1/
│   │   │   │   ├── routers/
│   │   │   │   │   ├── mcp.py           # /mcp/tools endpoints
│   │   │   │   │   └── health.py
│   │   │   │   └── dependencies.py      # DB session, auth
│   │   │   ├── core/
│   │   │   │   ├── config.py            # Settings (env vars)
│   │   │   │   └── celery_app.py        # Celery worker
│   │   │   ├── models/                  # SQLAlchemy models
│   │   │   │   ├── taxpayer.py
│   │   │   │   ├── tax_obligation.py
│   │   │   │   └── procedure_guide.py
│   │   │   ├── schemas/                 # Pydantic schemas (strict)
│   │   │   ├── services/
│   │   │   │   ├── taxpayer_service.py  # verify_niu, get_taxpayer
│   │   │   │   ├── tax_service.py       # compute_obligations, penalties
│   │   │   │   ├── fiscal_data_manager.py  # Cache-Aside logic
│   │   │   │   └── dgi_collector.py     # httpx scraper + BS4 parser
│   │   │   ├── registry.py              # MCP tool → function mapping
│   │   │   └── main.py
│   │   ├── alembic/                     # DB migrations
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── frontend/                        # React / Next.js app
│       ├── components/
│       │   ├── chat/
│       │   │   ├── ChatTimeline.tsx
│       │   │   └── ToolIndicator.tsx    # "Fetching from DGI..." animation
│       │   └── widgets/
│       │       ├── FiscalStatusBadge.tsx  # Green/Red NIU badge
│       │       ├── TaxSummaryCard.tsx     # FCFA breakdown card
│       │       └── DeadlineCalendar.tsx   # Timeline widget
│       ├── app/
│       └── package.json
├── docker-compose.yml
├── .env.example
└── README.md                            # ← you are here
```

---

## Getting Started

### Prerequisites

- Docker & Docker Compose v2
- Python 3.12+
- Node.js 20+ and npm / pnpm
- [Ollama](https://ollama.com/download) installed locally

### Backend Setup

```bash
# 1. Clone the repository
git clone https://github.com/your-org/mboagov-fiscal.git
cd mboagov-fiscal

# 2. Copy and configure environment variables
cp .env.example .env
# Edit .env — set DATABASE_URL, REDIS_URL, DGI_BASE_URL, etc.

# 3. Create and activate a virtual environment
cd apps/mcp-server
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run database migrations
alembic upgrade head

# 6. Start the FastAPI server
uvicorn app.main:app --reload --port 8000
```

**Validate the backend is running:**

```bash
# Open Swagger UI
open http://localhost:8000/docs

# Test verify_niu with a real NIU via curl
curl -X POST http://localhost:8000/mcp/tools/execute/verify_niu \
  -H "Content-Type: application/json" \
  -d '{"niu": "M062312345678X"}'

# Expected response (active taxpayer)
{
  "status": "ACTIVE",
  "raison_sociale": "BISCUITERIE DU CENTRE SARL",
  "niu": "M062312345678X",
  "source": "cache",
  "cached_at": "2025-06-09T10:22:00Z"
}
```

### LLM Setup (Ollama)

```bash
# Pull the quantised model (~1.3 GB download)
ollama pull llama3.2:1b-instruct-q4_K_M

# Verify it runs
ollama run llama3.2:1b-instruct-q4_K_M "Bonjour, peux-tu vérifier un NIU ?"
```

**Connect your MCP-compatible client (Cursor / Claude Desktop):**

Add the following to your `mcpServers` configuration file:

```json
{
  "mcpServers": {
    "mboagov-fiscal": {
      "url": "http://localhost:8000/mcp",
      "transport": "http"
    }
  }
}
```

Then in your editor, ask: *"Vérifie le statut fiscal du NIU M062312345678X."* — if the editor's AI calls your FastAPI tool and returns the result, your MCP layer is fully validated. **Take a screenshot of the logs for your project documentation.**

### Frontend Setup

```bash
cd apps/frontend
npm install            # or: pnpm install

# Point to the local backend
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" >> .env.local

npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to see the chat interface.

---

## API Reference

### MCP Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/mcp/tools` | List all registered MCP tools with their JSON schemas |
| `POST` | `/mcp/tools/execute/{tool_name}` | Execute a specific tool by name |
| `GET` | `/health` | Health check |

### Tool execution payload

```json
POST /mcp/tools/execute/verify_niu
{
  "niu": "M062312345678X"
}
```

```json
POST /mcp/tools/execute/compute_tax_obligations
{
  "regime": "simplifie",
  "chiffre_affaires": 4500000,
  "trimestre": "Q2-2025",
  "localisation": "Yaoundé"
}
```

---

## MCP Tools Catalogue

| Tool name | Description | Key inputs | Output schema |
|---|---|---|---|
| `verify_niu` | Verify taxpayer compliance status at DGI | `niu: str` | `{status, raison_sociale, niu, source, cached_at}` |
| `compute_tax_obligations` | Calculate tax dues (CGI-based engine) | `regime, chiffre_affaires, trimestre` | `{base_imposable, taux, montant_fcfa, date_limite}` |
| `get_fiscal_deadlines` | Retrieve upcoming fiscal deadlines | `month: str (optional)` | `[{deadline_label, date, penalty_after}]` |
| `get_procedure_guide` | Fetch official step-by-step admin procedure | `procedure_name: str` | `{steps: [], documents_required: []}` |

---

## Cache-Aside Strategy

To protect against DGI portal instability and IP throttling, the backend implements the **Cache-Aside pattern** (also known as Lazy Loading):

```
User request
      │
      ▼
FiscalDataManager.get(niu)
      │
      ├─► Cache HIT (< 24h old) ──► Return local data (< 10ms)
      │
      └─► Cache MISS or EXPIRED
                │
                ▼
          DGICollector.fetch(niu)   ← Single HTTP request to impots.cm
                │
                ▼
          Store in PostgreSQL (timestamp = NOW())
                │
                ▼
          Return fresh data
```

**Why this matters:**
- Without caching: 4–5s latency per request + risk of IP ban at volume.
- With cache-aside: ~10ms for warm data, one DGI request per NIU per 24 hours.
- The TTL is configurable via `CACHE_TTL_HOURS` in `.env`.

---

## LLM Strategy & Model Choice

### Current model: `llama3.2:1b-instruct-q4_K_M`

This is a deliberate engineering trade-off, not a hardware limitation. Four justifications:

**1. Fast iteration loop (PoC validation)**
At ~1.3 GB, the model loads in seconds on any development machine or standard Docker container. This enables rapid iteration on MCP route logic without GPU infrastructure.

**2. MCP function calling compliance**
Despite its small size, Llama 3.2 Instruct was specifically trained by Meta for structured instruction following and tool/function calling. The model can read the `/mcp/tools` catalogue and return clean JSON without hallucinating tool names or parameters.

**3. Data sovereignty (eGov context)**
Running the model locally via Ollama ensures 100% sovereign architecture. No Cameroonian taxpayer data (NIU, revenue figures, identity) is ever sent to third-party American APIs (OpenAI, Anthropic, etc.). This is a mandatory requirement for any GovTech deployment.

**4. Model-agnostic codebase (scale-up path)**
The LLM integration layer is fully decoupled. Upgrading the model requires changing a single environment variable:

| Phase | Model | Infrastructure | Justification |
|---|---|---|---|
| Development / PoC | `llama3.2:1b-instruct-q4_K_M` | Local machine / Standard Docker | ~2 GB RAM, near-zero latency, fast MCP protocol validation |
| Production | `llama3.3:70b-instruct` | Sovereign cloud server + GPU (e.g. MINPOSTEL datacenter) | Maximum accuracy, complex fiscal reasoning across the full CGI |

```bash
# Switch to production model — no code changes required
LLM_MODEL=llama3.3:70b-instruct uvicorn app.main:app
```

---

## Data Pipeline

The fiscal data ingestion pipeline follows a 4-layer architecture:

```
Layer 1 · Ingestion      Excel / CSV files from DGI official exports
             │
             ▼
Layer 2 · Transformation  Pandas cleaning + normalisation
             │             (deduplication, type coercion, FCFA formatting)
             ▼
Layer 3 · Persistence     Async SQLAlchemy bulk UPSERT → PostgreSQL
             │
             ▼
Layer 4 · Orchestration   Pipeline Manager (Celery beat scheduler)
```

Run the pipeline manually:

```bash
cd apps/mcp-server
python -m app.pipeline.run --source data/cgi_2024.xlsx
```

---

## Security & Compliance

| Concern | Measure |
|---|---|
| **Data sovereignty** | 100% local LLM via Ollama — no data leaves the server |
| **DGI rate limiting** | Cache-Aside pattern limits requests to 1 per NIU per 24h |
| **API authentication** | JWT RS256 tokens on all `/mcp/` endpoints |
| **Input validation** | Strict Pydantic schemas — no raw string passthrough to scraper |
| **Audit logging** | Every tool execution logged with timestamp, tool name, and anonymised input |
| **HTTPS** | TLS via Let's Encrypt on all production endpoints |

---

## Roadmap

- [x] FastAPI MCP server with 4 core tools
- [x] Cache-Aside pattern for DGI scraping
- [x] Ollama integration (Llama 3.2 1B)
- [x] React frontend with fiscal status badge and tax summary card
- [ ] Deadline calendar widget with push notifications
- [ ] OCR pipeline for scanned tax documents
- [ ] SMS/WhatsApp notification channel for deadline alerts
- [ ] Multi-region support (OHADA zone: Côte d'Ivoire, Sénégal, RDC)
- [ ] Production migration to Llama 3.3 70B on sovereign GPU server
- [ ] MINPOSTEL datacenter deployment

---

## Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feat/your-feature-name`
3. Commit your changes: `git commit -m "feat: add NIU batch verification endpoint"`
4. Push to the branch: `git push origin feat/your-feature-name`
5. Open a Pull Request against `main`.

Please ensure all new MCP tools are documented in [MCP Tools Catalogue](#mcp-tools-catalogue) and covered by at least one integration test in `apps/mcp-server/tests/`.

---

## License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Built with ❤️ for Cameroon · MboaGov Fiscal · 2025
</p>
