# Backend (FastAPI) for Amrutam AI

## Endpoints
- POST `/api/remedy` — JSON body: `{ "symptoms": "..." }`; returns `{ structured: {...} }`
- POST `/api/skin` — multipart form-data with field `image`; returns `{ disease, confidence }`

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt

# Ensure the model path is correct
export MODEL_PATH="/absolute/path/to/best_efficientnet.pth"  # PowerShell: $env:MODEL_PATH="..."
export CORS_ALLOW_ORIGINS="*"                               # set to your Netlify origin in prod

uvicorn backend.server:app --host 0.0.0.0 --port 8000
```

## Deploy
- Provide environment variables on the host:
  - `MODEL_PATH` — absolute path to `best_efficientnet.pth`
  - `CORS_ALLOW_ORIGINS` — e.g. `https://YOUR-NETLIFY-SITE.netlify.app`
- Start command:
```bash
uvicorn backend.server:app --host 0.0.0.0 --port 8000
```

## Frontend wiring (Netlify)
- Set `NEXT_PUBLIC_API_URL` to your backend base URL in Netlify env settings.
- Redeploy the site.

