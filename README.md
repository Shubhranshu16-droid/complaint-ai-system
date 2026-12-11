# Hybrid Complaint AI & Triage System

A fault-tolerant complaint intake and triage prototype combining deterministic NLP rules, an optional external LLM adapter, TF-IDF cosine-similarity duplicate detection, and a JWT-protected admin dashboard.

## 1. Run Locally (2 Minutes)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

- **Web App & Admin Dashboard:** http://localhost:8000
- **Swagger API Docs:** http://localhost:8000/docs
- **Default Admin Login:** `admin` / `admin123`

## 2. Publish to GitHub

### Option A: One-Command Setup with GitHub CLI (`gh`)
```bash
git init
git add .
git commit -m "feat: initial working hybrid complaint AI prototype"
gh repo create complaint-ai-system --public --source=. --remote=origin --push
```

### Option B: Standard Git Push
```bash
git init
git add .
git commit -m "feat: initial working hybrid complaint AI prototype"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/complaint-ai-system.git
git push -u origin main
```

## 3. Run Automated Tests
```bash
pytest -v
```
