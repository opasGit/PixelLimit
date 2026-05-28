# E2E Checklist: Web Dashboard

Use this checklist to validate the local backend and React dashboard path:

Backend JSON source of truth -> REST API -> React dashboard -> manual usage update -> backend persistence.

## Prerequisites

- Backend dependencies installed from `backend/requirements.txt`
- Frontend dependencies installed from `frontend/package.json`
- Backend running on `http://localhost:8000`
- Frontend running on `http://localhost:5173`

## Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Checklist

- [ ] `GET /health` returns `{ "status": "ok", "version": "1.0.0" }`
- [ ] `GET /status` returns CLAUDE, CODEX, GEMINI in that order
- [ ] Dashboard loads without an offline warning while backend is running
- [ ] Provider cards show usage percent, remaining quota, and status
- [ ] ESP32 Preview shows the same three providers
- [ ] MascotMood reflects the worst current provider status
- [ ] Editing CLAUDE usage in the dashboard sends `PUT /providers/claude`
- [ ] After save, dashboard refreshes from `GET /status`
- [ ] Updated values persist in `backend/data/providers.json`

## Manual API Checks

```bash
curl http://localhost:8000/health
curl http://localhost:8000/status
curl -X PUT http://localhost:8000/providers/claude ^
  -H "Content-Type: application/json" ^
  -d "{\"usagePercent\":90,\"remaining\":100}"
curl http://localhost:8000/status
```

## Automated Checks

Backend:

```bash
cd backend
python -m pytest -q -p no:cacheprovider
```

Frontend:

```bash
cd frontend
npm install
cd ..
node frontend/node_modules/vitest/vitest.mjs --config frontend/vite.config.ts --run
node frontend/node_modules/typescript/bin/tsc -b frontend
node frontend/node_modules/vite/bin/vite.js build --config frontend/vite.config.ts
```

## Current Environment Notes

- Backend pytest passes with `python -m pytest -q -p no:cacheprovider`.
- Plain `python -m pytest -q` executes all collected tests and prints `............ [100%]`, but the process does not return to the shell before timeout in this Codex session. Use `-p no:cacheprovider` for local validation until the cache-provider hang is understood.
- Frontend dependency installation works from the repo root with `npm install --prefix frontend --cache "D:\AI workspace\PixelLimit\npmcache" --no-audit --no-fund`; running npm with `cwd=frontend` hits Node filesystem `EPERM` in this Codex session.
- Because the npm install timed out after dependencies were laid down but before `.bin` shims were created, validation used direct CLI entrypoints under `frontend/node_modules`.
- `T075` and `T078` should not be considered complete until README and full validation are finished.

## Pass Criteria

Web dashboard mode passes when backend tests complete cleanly, frontend tests/build complete cleanly, and a manual dashboard edit updates backend state and the visible dashboard values.

## Last Validation

Validated on 2026-05-28:

- Backend tests: 12 passed with `python -m pytest -q -p no:cacheprovider`
- Frontend tests: 6 passed with `node frontend/node_modules/vitest/vitest.mjs --config frontend/vite.config.ts --run`
- Frontend typecheck passed with `node frontend/node_modules/typescript/bin/tsc -b frontend`
- Frontend production build passed with `node frontend/node_modules/vite/bin/vite.js build --config frontend/vite.config.ts`
