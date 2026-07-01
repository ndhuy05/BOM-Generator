# BOM Generator

Turn a Bill-of-Materials **PDF** into a priced **`.xlsx`** spreadsheet.

Pipeline: upload PDF → extract text → **GLM** extracts materials → **Tavily** web
search finds price + supplier per material → export `.xlsx`.

- **Backend**: Python + FastAPI (see [`backend/README.md`](backend/README.md))
- **Frontend**: React + Vite (see [`frontend/README.md`](frontend/README.md))

## Quick start

### 1. Backend
```bash
cd backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
# .env already present with GLM_API_KEY and TAVILY_API_KEY
uvicorn app.main:app --reload
```

### 2. Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173, drop in a BOM PDF, and download the result.

## Notes
- Jobs are held in memory only (no database); restarting the backend clears them.
- Price/supplier data comes from live web search — accuracy is best-effort; the
  source URL is included in the spreadsheet so you can verify.
