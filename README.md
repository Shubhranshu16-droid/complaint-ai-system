# ComplaintAI — Hybrid Complaint Intake & Triage

A FastAPI application that accepts complaints, detects language, classifies and prioritizes issues, routes them to a department, identifies potentially similar complaints, and provides a JWT-protected administrator dashboard.

The AI pipeline combines deterministic baseline rules with an optional external LLM adapter. If the LLM is not configured or unavailable, the baseline pipeline remains available.

## Features

- Complaint intake through a lightweight web interface and REST API.
- Rule-based multilingual classification and prioritization.
- Optional LLM-assisted analysis with a deterministic fallback.
- TF-IDF cosine-similarity duplicate suggestions.
- Department routing and generated complaint summaries.
- JWT-protected administrator endpoints and status updates.
- SQLite persistence for local development.
- Automated tests with GitHub Actions.

## Technology

- Python 3.11+
- FastAPI, Pydantic and Uvicorn
- scikit-learn TF-IDF and cosine similarity
- PyJWT and PBKDF2-HMAC-SHA256 password hashing
- SQLite
- Optional OpenAI-compatible chat-completions endpoint

## Quick start

### 1. Create an environment

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure credentials

```bash
# Windows PowerShell
Copy-Item .env.example .env
# macOS/Linux
cp .env.example .env
```

Edit `.env` and set your own `ADMIN_USERNAME` and `ADMIN_PASSWORD`. Admin login is deliberately disabled when these values are absent; there is no built-in default administrator password.

For local development, the application creates a process-local random JWT signing key when `JWT_SECRET` is blank. Existing tokens become invalid after an application restart. For production, set `APP_ENV=production`, provide a unique `JWT_SECRET` of at least 32 characters, and use a strong administrator password of at least 12 characters. The application refuses to start in production if these settings are missing or too weak.

Generate a signing secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Never commit your real `.env` file or credentials.

### 3. Start the application

```bash
uvicorn app.main:app --reload --port 8000
```

- Web application: http://localhost:8000
- Interactive API documentation: http://localhost:8000/docs
- Health endpoint: http://localhost:8000/api/health

### 4. Run tests

```bash
pytest -v
```

## API overview

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET | `/api/health` | Health and configuration status | Public |
| POST | `/api/complaints` | Analyze and submit a complaint | Public |
| POST | `/api/complaints/check-duplicates` | Preview similar complaints | Public |
| POST | `/api/auth/login` | Obtain an administrator JWT | Public |
| GET | `/api/admin/complaints` | List complaints and dashboard statistics | Bearer JWT |
| PATCH | `/api/admin/complaints/{id}/status` | Update complaint status | Bearer JWT |

See the interactive Swagger UI at `/docs` for request and response schemas.

## Architecture

1. FastAPI validates incoming complaint payloads.
2. The hybrid AI engine runs the deterministic baseline and optionally consults the configured LLM adapter.
3. TF-IDF cosine similarity finds potentially related existing complaints.
4. The application stores the analyzed complaint in SQLite.
5. Administrators authenticate with configured credentials and receive a time-limited JWT to access protected operations.

## Configuration

All configuration is supplied through environment variables (or a local, untracked `.env` file). See [`.env.example`](.env.example) for the complete list.

| Variable | Purpose |
|---|---|
| `APP_ENV` | Runtime mode: `development` or `production` |
| `JWT_SECRET` | JWT signing key; mandatory in production |
| `JWT_EXPIRE_MINUTES` | JWT lifetime |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` | Administrator credentials |
| `DATABASE_PATH` | SQLite database file |
| `DUPLICATE_THRESHOLD` | Similarity threshold |
| `LLM_API_KEY` | Optional LLM provider key |
| `LLM_API_URL` / `LLM_MODEL` | OpenAI-compatible endpoint and model |
| `LLM_TIMEOUT_SECONDS` | LLM request timeout |

## Security notes

- Configure unique administrator credentials before enabling dashboard access.
- Production startup validates the JWT signing key and administrator credentials.
- Keep secrets in deployment environment settings or a secret manager.
- Use HTTPS, rate limiting, monitoring, backups and a managed database for public production deployments.
- Review [SECURITY.md](SECURITY.md) before deploying.

## Current scope and production considerations

This repository is a prototype/reference implementation, not a claim of production certification. Before handling real or sensitive complaints, add and verify rate limiting, broader API/security tests, data-retention controls, audit logging, database migrations, backups, and an appropriate production database such as PostgreSQL. Review privacy and access requirements for the organization operating the service.

## Contributing

1. Create a feature branch.
2. Install dependencies and run `pytest -v`.
3. Submit a pull request describing the change and its tests.

## License

No license is currently declared. Add a license file before permitting reuse or redistribution.
