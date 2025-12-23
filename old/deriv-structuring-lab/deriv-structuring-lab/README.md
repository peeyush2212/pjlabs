# Derivatives & Structuring Lab (v1)

A desk-style **Inputs → Run ID → Outputs → Export** workbench:

- Vanilla option pricing + Greeks (Black–Scholes)
- A basic 2-leg structure: call spread
- Scenario repricing (spot / rates / vol shocks)
- Macro module: pulls the latest **US Treasury par yield curve** from the official Treasury XML feed and caches it

All pricing runs are stored in a database as auditable records.

---

## 0) Prerequisites (your machine)

- Node.js (LTS) + npm
- Python 3.11+ (recommended)
- Git

---

## 1) Run locally (no cloud yet)

### Backend (FastAPI)

**Windows (PowerShell):**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

**macOS/Linux:**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

You should now have:
- API health: http://localhost:8000/health
- API docs (Swagger): http://localhost:8000/docs

### Frontend (Next.js)

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open: http://localhost:3000

---

## 2) Data policy (matches your constraint)

- **No proprietary market data is required.**
- Deals are priced from **user inputs** (spot/strike/vol/r/q).
- Macro rates are pulled from **US Treasury’s official daily XML feed** and cached (you can refresh it from the UI). 

Treasury feed URL structure is documented by Treasury. 

---

## 3) Move the DB to Supabase (Postgres)

1. Create a Supabase project.
2. In the Supabase dashboard, click **Connect** and copy a connection string.

Recommended for Render/Fly: use a **pooler session mode** connection string (IPv4 friendly for persistent servers). Supabase documents direct vs pooler options and when to use each. 

3. Put the connection string into `backend/.env`:

```env
DATABASE_URL=postgres://...
CORS_ORIGINS=http://localhost:3000
ENV=dev
```

Restart the backend. Tables are created automatically on startup (MVP mode).

---

## 4) Deploy (Option A)

### A) Backend on Render

Render’s FastAPI guide uses:
- **Build:** `pip install -r requirements.txt`
- **Start:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

For this repo, the start module is `app.main:app`:

**Start Command:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Set environment variables in Render:
- `DATABASE_URL` (Supabase pooler session string)
- `CORS_ORIGINS` (your Vercel domain later; for now you can set it to `https://YOURPROJECT.vercel.app`)
- `ENV=prod`

### B) Frontend on Vercel

- Import the `frontend/` folder as a Next.js project.
- Add `NEXT_PUBLIC_API_BASE_URL` to Vercel env vars, pointing to your Render service URL.

Vercel automatically provisions SSL certificates when you add a domain to a project (and DNS is configured). Until you buy a domain, use the default `*.vercel.app` domain.

---

## 5) Roadmap to make it “Trading & Structuring” grade (next)

- Term-sheet PDF generator (from Run ID)
- Vol surface upload (CSV) + strike-dependent vols
- Curve interpolation inside pricer (use cached Treasury curve, versioned)
- Lifecycle view for a simple note (observation dates → call/knock-in state → cashflows)
- “Parallel run reconciliation” page (same deal inputs, different model config)
