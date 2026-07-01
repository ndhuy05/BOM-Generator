# BOM Generator — Frontend

React + Vite UI for the BOM Generator.

## Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

The backend is expected at `http://localhost:8000`. To override, create a
`.env` (or `.env.local`) with:

```
VITE_API_URL=http://localhost:8000
```

## Usage

1. Drop a BOM PDF onto the upload zone (or click to browse).
2. Click **Generate BOM** — the page polls the backend and shows live progress.
3. When done, download the generated `.xlsx`.
