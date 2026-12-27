<div align="center">

# 📰 AgentWire

**A self-hosted coding-agent news platform (Telegram Bot + Web Portal) that tracks releases, breaking changes, and security updates across coding agents — Claude Code, OpenAI Codex, Antigravity, Cursor, Windsurf, Cline, MCPs and beyond — turning raw feeds into actionable technical briefs.**

[What it covers](#what-it-covers) · [Architecture](#architecture) · [Sources](#sources) · [Tech Stack](#tech-stack) · [Quick Start](#quick-start) · [Roadmap](#roadmap)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Self-Hosted](https://img.shields.io/badge/self--hosted-yes-success)](https://github.com/rafaelmaia-dev/bot_noticias_ia)

</div>

---

## What is this?

**AgentWire** is an open-source, self-hosted platform designed with **Secure by Design** and **DevSecOps** principles to keep developers, Information Systems students, and vibe coders ahead of the fast-moving **coding agents** ecosystem — without chasing scattered changelogs, GitHub releases, and social feeds.

It combines automated collection and Telegram delivery with a **Web Portal** for browsing, comparing agent changelogs, and manually publishing breaking updates (*Human-in-the-Loop*).

It runs independent, containerized processes over a shared PostgreSQL database:

- **Worker** — an async pipeline that fetches sources, sanitizes untrusted HTML/URLs against XSS, deduplicates articles, calls the [Groq API](https://groq.com) for structured LLM briefs, and dispatches updates to Telegram.
- **API & Web Portal** — a FastAPI REST service (JWT-protected for admin publishing) powering a clean Web Portal for querying news by coding agent, manual submission with instant Telegram dispatch, and a public `/status` DevSecOps transparency dashboard.

> AgentWire is **not** an autonomous AI agent. It is a deterministic, auditable data pipeline *about* coding agents: every step has a well-defined contract, and the LLM is used only for structured summarization.

Built as a portfolio project to demonstrate clean async backend architecture, defensive coding (CIA Triad, OWASP Top 10, Privacy by Design / LGPD), containerization, automated testing, and DevSecOps CI/CD pipelines.

---

## What it covers & Key Differentiators

100% focused on **Coding Agents** (Claude Code, OpenAI Codex, Antigravity/Gemini, Cursor, Windsurf, Cline, Aider, GitHub Copilot, MCPs, and code-focused models):

- **Actionable Technical Briefs (*Structured LLM Outputs*)** — instead of vague summaries, extracts *Agent/Tool*, *New Features*, *Breaking Changes & Workflow/Pricing Impact*, *Security/Permission Alerts*, and a *Quick-Try Snippet*.
- **Automation + Human-in-the-Loop** — automated Worker collection combined with authenticated manual publishing via the Web Portal (with optional instant Telegram broadcast).
- **Event Deduplication** — prevents spam by grouping multiple sources reporting the same coding-agent release.
- **DevSecOps & Privacy by Design (`/status`)** — transparent system health, automated security posture (SonarQube/SonarCloud, Bandit, pip-audit, Gitleaks, Trivy), and minimal data collection (LGPD).

---

## Architecture

```
+----------------------------------------------------------+
|                     Worker Process                       |
|                                                          |
|  APScheduler --> Fetcher (HTTPX) --> Parser (nh3 / XSS)  |
|                                          |               |
|                                   Deduplication          |
|                                          |               |
|                                     PostgreSQL           |
|                                          |               |
|                         Summarizer (Groq Structured)     |
|                                          |               |
|                          Dispatcher (Telegram Bot API)   |
+----------------------------------------------------------+

+----------------------------------------------------------+
|                 API Process & Web Portal                 |
|                                                          |
|   Web Portal --> FastAPI --> Routers --> PostgreSQL      |
|                   (JWT auth for admin publishing)        |
+----------------------------------------------------------+
```

---

## Sources

Each source is a **connector** with the same interface, so a new one can be added without touching the rest of the pipeline. Structured sources (RSS and APIs) are preferred over page scraping, which breaks whenever a site changes its layout. Every message links back to the original source.

| Source                              | How it is read                    | Status      |
|-------------------------------------|-----------------------------------|-------------|
| RSS feeds (official blogs, changelogs) | Feed fetcher                   | In progress |
| GitHub releases                     | Atom feeds / GitHub API           | Planned     |
| Hacker News                         | Open API                          | Planned     |
| Hugging Face                        | Hub API polling + blog RSS        | Planned     |

> Webhooks are intentionally not used: they need a public endpoint, which would break the goal of running on anyone's own machine.

---

## Tech Stack

| Layer        | Technology                                    |
|--------------|-----------------------------------------------|
| API          | FastAPI + Pydantic v2                         |
| ORM          | SQLAlchemy 2.0 (async) + asyncpg              |
| Database     | PostgreSQL                                    |
| Scheduler    | APScheduler                                   |
| LLM          | Groq API                                      |
| Delivery     | Telegram Bot API                              |
| Testing      | pytest + pytest-asyncio + pytest-cov          |
| Code Quality | SonarQube (local Docker) / SonarCloud + Ruff  |
| Security     | nh3 (Rust HTML5 XSS sanitizer), gitleaks, bandit, pip-audit, Trivy |
| Container    | Docker + Docker Compose                       |
| CI/CD        | GitHub Actions                                |

> Some of these tools are introduced progressively. See the [Roadmap](#roadmap) for what is in place.

---

## Quick Start

**1. Clone the repository and set up your environment:**

```bash
git clone https://github.com/rafaelmaia-dev/bot_noticias_ia.git
cd bot_noticias_ia

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Configure your environment variables:**

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```dotenv
# Environment ("dev", "test", "qa", or "prod")
APP_ENV=dev

# Database (must end with /agentwire_<APP_ENV>, or /agentwire in prod)
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/agentwire_dev

# Telegram — get your token from @BotFather
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
TELEGRAM_CHAT_ID=your-chat-or-group-id

# Groq — get your key at console.groq.com
GROQ_API_KEY=your-groq-api-key

# Delivery settings
DELIVERY_MODE=digest          # "digest" or "realtime"
DIGEST_SCHEDULE=08:00,18:00   # HH:MM, comma-separated
DIGEST_MAX_ARTICLES=10
```

**3. Run database migrations:**

```bash
alembic upgrade head
```

**4. Start the worker:**

```bash
python -m worker.scheduler
```

> Docker Compose support (API + Worker + PostgreSQL as containers) is coming in Phase 3.

---

## Getting Started (Manual Setup)

> **Prerequisites:** Python 3.11+, PostgreSQL running locally or via Docker.

```bash
# Spin up PostgreSQL quickly with Docker
docker run -d \
  --name agentwire-db \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=agentwire \
  -p 5432:5432 \
  postgres:16-alpine
```

Then follow the [Quick Start](#quick-start) steps above.

---

## Environments

The project separates four environments, each with its own database and its own Telegram setup, so tests and experiments never touch real data.

| Environment | Database           | Telegram                          | Purpose                          |
|-------------|--------------------|-----------------------------------|----------------------------------|
| `dev`       | `agentwire_dev`    | QA bot                            | Local development                |
| `test`      | `agentwire_test`   | Mocked, never real                | pytest and CI                    |
| `qa`        | `agentwire_qa`     | QA bot and QA chat                | Watching real deliveries arrive  |
| `prod`      | `agentwire`        | Production bot and chat           | Real use                         |

Changes are promoted `dev → qa → prod`. The application refuses to start if the database name does not match the environment (`APP_ENV`). Each environment gets its own `.env.<environment>` file, with a committed `.env.<environment>.example` that contains no real values.

> This setup is rolled out progressively, with Docker Compose profiles arriving in Phase 3.

---

## Testing & Security

Anything not covered by the test suite or the CI is not considered guaranteed.

- **Isolated test database** — tests never read or write real data and never use real Telegram or Groq credentials. The suite aborts if it is not running in the `test` environment.
- **External APIs are mocked** in unit tests. Real calls only happen in explicit integration tests.
- **Cumulative regression tests** — every fixed bug gets a test that fails with the old code and passes with the fix, and it stays in the suite for good.
- **Coverage targets** — 70% overall, 90% for critical modules (config, parsing, input sanitization, dispatcher, auth). Coverage becomes a CI gate once every Phase 1 file has tests.
- **Untrusted input** — feeds come from third parties, so parsing is tested against malformed XML, oversized titles, scripts in HTML and dangerous URL schemes.
- **No secrets in logs or in Git** — checked by tests and by gitleaks.
- **Security checks in the pipeline** — bandit (static analysis), pip-audit (vulnerable dependencies) and Trivy (container images). The CI fails if any of them does.

---

## Roadmap

### Phase 0 — Scaffolding (done)
- [x] Project structure, `.venv`, `requirements.txt`, Alembic, `.gitignore`, MIT License
- [x] `src/config.py` — settings management via Pydantic Settings (`APP_ENV` validation against database name + unit tests in `tests/test_config.py`)
- [x] `src/database.py` — async SQLAlchemy engine + session factory

### Phase 1 — Core Pipeline (in progress)
- [x] SQLAlchemy models: `Feed`, `Article`, `Delivery` (`src/models/`) with unique constraints and 1:N / 1:1 relationships
- [x] Alembic async migrations (`alembic/`) applied to isolated `agentwire_dev` database
- [x] Article repository (`src/repositories/article_repository.py`) — URL deduplication check (`article_exists`) and persistence (`save_article`)
- [x] RSS fetcher (`worker/fetcher.py`, `worker/exceptions.py`) — async HTTPX client with granular connect/read timeouts, `FetchError` exception chaining, dependency injection (`client`), and `MockTransport` unit tests (`tests/test_fetcher.py`)
- [x] Content parser & XSS sanitizer (`worker/parser.py`) — strict `http`/`https` URL allowlisting, Rust-backed HTML5 sanitization (`nh3` + `html.unescape`), and 500-char title truncation
- [ ] Groq summarizer (`worker/summarizer.py`) — structured technical briefs for coding agents
- [ ] Telegram dispatcher (`worker/dispatcher.py`)
- [ ] APScheduler job orchestration (`worker/scheduler.py`)
- [ ] Tests for every module, written alongside it (`tests/test_config.py` & `tests/test_fetcher.py` done; `tests/test_parser.py` in progress)

### Phase 2 — REST API
- [ ] Pydantic v2 schemas (structured coding-agent briefs, request/response models)
- [ ] Feed CRUD & manual article publishing endpoints (JWT-protected, Argon2/bcrypt)
- [ ] Article query endpoints (public, with pagination and agent/tool filters)
- [ ] Integration tests with an isolated test database (`agentwire_test`)
- [ ] OpenAPI documentation with examples

### Phase 3 — Containerization
- [ ] Multi-stage Dockerfile for the API
- [ ] Dockerfile for the worker
- [ ] `docker-compose.yml` orchestrating API + Worker + PostgreSQL, with `dev`, `qa`, `prod` and `test` profiles
- [ ] `.env.<environment>.example` files with all required variables documented

### Phase 4 — DevSecOps CI/CD Pipeline
- [ ] Local SonarQube (Docker) + GitHub Actions: lint (Ruff) → tests (pytest + coverage gate) → SonarCloud SAST scan
- [ ] Security checks: gitleaks (Secrets), bandit (SAST), pip-audit (SCA)
- [ ] Docker image build step
- [ ] Trivy container vulnerability scan on built images
- [ ] Push to GitHub Container Registry
- [ ] Automated deploy on merge to `main`

### Phase 5 — Web Portal & Observability
- [ ] Web Portal frontend consuming the secured FastAPI (feed by coding agent, comparison matrix, authenticated manual publishing)
- [ ] `/status`, `/health`, and `/ready` transparency & observability endpoints
- [ ] Structured JSON logging & Prometheus metrics (delivery count, fetch errors)

### Source expansion *(after the core pipeline)*
- [ ] Common connector interface for all sources
- [ ] GitHub releases
- [ ] Hacker News
- [ ] Hugging Face (Hub API polling + blog RSS)

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines on how to set up your development environment and submit pull requests.

---

## License

This project is licensed under the [MIT License](./LICENSE).
