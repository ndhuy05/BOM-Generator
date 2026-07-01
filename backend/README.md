# BOM Generator — Backend

FastAPI service that turns a Bill-of-Materials PDF into a structured `.xlsx`
using GLM (Zhipu) for extraction and Tavily for price/supplier lookup.

## Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your keys (already provided):

```
GLM_API_KEY=...
TAVILY_API_KEY=...
GLM_MODEL=glm-4.5
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

## Run

```bash
uvicorn app.main:app --reload
```

API docs at http://localhost:8000/docs.

## Endpoints

| Method | Path                    | Description                              |
|--------|-------------------------|------------------------------------------|
| POST   | `/jobs`                 | Upload a PDF (multipart `file`). Returns `{job_id}`. |
| GET    | `/jobs/{id}`            | Poll job status (`queued`, `extracting`, `searching`, `done`, `error`) + materials so far. |
| GET    | `/jobs/{id}/download`   | Download the generated `.xlsx` (only when `done`). |

## How it works

1. **PDF → text** with PyMuPDF.
2. **Text → materials** with GLM (structured JSON: name, spec, quantity, unit).
3. **Materials → price/supplier** with Tavily (one search per material, streamed as progress).
4. **Materials → `.xlsx`** with openpyxl.

Jobs are held **in memory only** (no database); they are lost when the server restarts.
