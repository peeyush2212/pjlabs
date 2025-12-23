# Step 6 — UI polish + deploy-ready (single server)

This step keeps the same architecture (one FastAPI service serving both API + UI) and adds:

- Cleaner header + footer branding
- Button label update: **"Compute Price"**
- Minor UX polish (loading spinner on the pricer page)
- Removes Pydantic list constraint deprecation warnings (uses `min_length` / `max_length`)

Everything still works locally with one command, and the same codebase can be deployed publicly.

---

## Run locally (Windows PowerShell)

```powershell
cd backend
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload --port 8000
```

Open:

- UI: http://127.0.0.1:8000
- Docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

---

## Pages

- `/` Home
- `/pricer` Instrument pricer (catalog + method toggles + tooltips)
- `/portfolio` Multi-leg builder + save portfolios + scenario grid + payoff preview
- `/scenario` Scenario reprice
- `/batch` CSV batch upload
- `/runs` Run history

---

## Storage

By default, runs + portfolios are stored in a local SQLite file:

- `./app.db`

You can override with an environment variable:

```text
DATABASE_URL=sqlite:///./app.db
```

---

## Deploy publicly (one link)

The simplest path is to deploy this as **one web service**.

High-level steps:

1. Create a GitHub repo and push this folder.
2. Create a new web service on your hosting provider from the repo.
3. Set the start command to:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

4. Deploy — you’ll receive a public URL you can share.

Notes:

- Many platforms use **ephemeral disks** on free tiers. If the service restarts, your local `app.db` may reset.
- To make history persistent, you can point `DATABASE_URL` to a managed Postgres database later.
