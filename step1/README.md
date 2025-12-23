# Step 1 — Minimal usable web app (inputs → outputs)

This step gives you the **smallest functioning chunk**: a single Python web server that:
- serves a simple UI at `http://localhost:8000`
- exposes an API endpoint for pricing a vanilla option (`/api/v1/pricing/vanilla`)
- includes tests so you can verify the math + API behavior

No database and no separate frontend toolchain in step 1 — **just Python**.

---

## Folder layout

```
step1/
  backend/
    app/
      api/
      core/
      services/
      static/
      main.py
    tests/
    requirements.txt
    .env.example
  README.md
```

---

## Run it on Windows (PowerShell)

1) Open PowerShell and go to the backend folder (use your real path):

```powershell
cd "C:/Users/Peeyush Jha/OneDrive/Desktop/projects/Website/step1/backend"
```

2) Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is blocked, run this once (current terminal only):

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

3) Install dependencies:

```powershell
pip install -r requirements.txt
```

4) Create a local `.env`:

```powershell
copy .env.example .env
```

5) Run tests:

```powershell
pytest
```

6) Start the server:

```powershell
uvicorn app.main:app --reload --port 8000
```

7) Open the app:
- UI: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

---

## Next steps (future)

- Add a database (runs history, saved deals)
- Add multi-leg structures
- Add curve and surface inputs
- Split into separate frontend/back-end deployments
