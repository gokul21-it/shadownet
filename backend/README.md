# SHADOWNET Backend API

FastAPI backend service for SHADOWNET — College AI Early-Warning Platform.

## Quickstart

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run API Server
```bash
python -m uvicorn app.main:app --reload --port 8000
```

### 3. Verify Health Endpoint
```bash
curl http://localhost:8000/api/health
```
Expected response:
```json
{
  "status": "ok",
  "service": "SHADOWNET"
}
```
