# Step 2 — Sleek UI (single-server)

This step keeps the same simple setup as Step 1:
- one FastAPI app
- serves the UI at `http://127.0.0.1:8000`
- exposes an API at `/api/v1/pricing/vanilla`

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

Then open:
- UI: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs

