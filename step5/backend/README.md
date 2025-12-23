# Step 4 — Runs + Scenario Reprice + CSV Batch Upload (single-server)

This step keeps the same workflow (one command to run) but adds the first "platform" features:

- Multi-page UI (real URLs)
- **Run history** saved to a local SQLite DB (`./app.db` by default)
- **Scenario reprice** (base vs shocked)
- **CSV batch upload** (vanilla + call spread), including a downloadable results CSV

Nothing requires external data. All pricing is driven by user inputs (or CSV uploads).

---

## Run (Windows PowerShell)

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
- `/vanilla` Vanilla pricing
- `/call-spread` Call spread pricing
- `/scenario` Scenario reprice (vanilla)
- `/batch` CSV batch upload
- `/runs` Run history + run details

---

## Database

By default, a local SQLite file is created in the backend folder:

- `./app.db`

You can override it with an environment variable:

- `DATABASE_URL=sqlite:///./app.db`
