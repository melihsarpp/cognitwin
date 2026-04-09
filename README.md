# CogniTwin Backend (Windows Setup)

This repository hosts the CogniTwin backend that LibreChat connects to using OpenAI-compatible routes.

## Runtime requirement

- Python `3.11.x` (project marker: `.python-version`)

## 1) Create a clean virtual environment (PowerShell)

```powershell
cd C:\Users\melih\OneDrive\Masaüstü\bitirme_projesi\cognitwin
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2) Start backend

```powershell
python -m uvicorn src.services.api.app:app --host 0.0.0.0 --port 8000
```

## 3) Verify backend health (new PowerShell terminal)

```powershell
cd C:\Users\melih\OneDrive\Masaüstü\bitirme_projesi\cognitwin
.\.venv\Scripts\Activate.ps1
Invoke-RestMethod http://127.0.0.1:8000/v1/models
```

Expected: JSON with model ids including `cognitwin-student-llm` and `cognitwin-developer`.

Optional chat check:

```powershell
$body = @{
  model = "cognitwin-student-llm"
  messages = @(@{ role = "user"; content = "Merhaba" })
  stream = $false
} | ConvertTo-Json -Depth 6

Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/v1/chat/completions `
  -ContentType "application/json" `
  -Body $body
```

## 4) Verify LibreChat connectivity

LibreChat is configured outside this repository. Keep using:
- `infra/librechat/librechat.yaml`
- `infra/librechat/.env.example`
- `infra/librechat/docker-compose.override.yml.example`

In LibreChat config, `baseURL` should point to:
- `http://host.docker.internal:8000/v1/` (when LibreChat runs in Docker on the same Windows host)

## Troubleshooting (startup crash)

If startup still fails, run:

```powershell
python -c "import sys; print(sys.version)"
python -c "import chromadb, pydantic, fastapi; print('chromadb', chromadb.__version__); print('pydantic', pydantic.__version__); print('fastapi', fastapi.__version__)"
```

With this repo, expected major versions are:
- Python `3.11.x`
- `chromadb 1.5.7`
- `pydantic 2.12.5`
- `fastapi 0.135.3`
