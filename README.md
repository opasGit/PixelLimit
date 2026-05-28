# PixelLimit Focus MVP

PixelLimit is a local-only usage monitor for CLAUDE, CODEX, and GEMINI. The backend is the source of truth, the React dashboard edits and previews usage state, and the ESP32 client displays the same state over USB Serial or Wi-Fi.

## Project Layout

```text
backend/                 FastAPI API and JSON source of truth
frontend/                React + Vite + MUI dashboard
esp32/                   PlatformIO firmware for ESP32 + TFT + LVGL
design-reference/        Read-only UI reference files
docs/                    E2E checklists and implementation notes
specs/001-pixellimit-focus-mvp/tasks.md
```

## Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Useful checks:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/status
curl -X PUT http://localhost:8000/providers/claude ^
  -H "Content-Type: application/json" ^
  -d "{\"usagePercent\":90,\"remaining\":100}"
curl -X POST http://localhost:8000/serial/push
```

Run backend tests:

```bash
cd backend
python -m pytest -q -p no:cacheprovider
```

## Frontend

From the repo root:

```bash
npm install --prefix frontend --cache "D:\AI workspace\PixelLimit\npmcache" --no-audit --no-fund
node frontend/node_modules/vitest/vitest.mjs --config frontend/vite.config.ts --run
node frontend/node_modules/typescript/bin/tsc -b frontend
node frontend/node_modules/vite/bin/vite.js build --config frontend/vite.config.ts
```

Run the dashboard:

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173`.

## ESP32 USB Serial Mode

In `esp32/src/config.h`:

```cpp
#define CONNECTION_MODE CONNECTION_MODE_SERIAL
```

Upload firmware:

```bash
cd esp32
pio run --target upload
```

Set backend serial port before starting backend:

```bash
set PIXELLIMIT_SERIAL_PORT=COM5
set PIXELLIMIT_SERIAL_BAUD=115200
```

Trigger a push:

```bash
curl -X POST http://localhost:8000/serial/push
```

See [docs/e2e-serial-mode.md](docs/e2e-serial-mode.md) and [docs/sample-serial-payloads.md](docs/sample-serial-payloads.md).

## ESP32 Wi-Fi Mode

In `esp32/src/config.h`:

```cpp
#define CONNECTION_MODE CONNECTION_MODE_WIFI
#define WIFI_SSID "your-wifi"
#define WIFI_PASSWORD "your-password"
#define API_HOST "192.168.1.100"
#define API_PORT 8000
```

Run backend on the LAN:

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

Upload firmware:

```bash
cd esp32
pio run --target upload
```

See [docs/e2e-wifi-mode.md](docs/e2e-wifi-mode.md).

## Notes

- `design-reference/` is read-only. Migrated UI components live in `frontend/src/components/`.
- Backend state is stored in `backend/data/providers.json`.
- This MVP has no authentication and no cloud dependency.

## Last Local Validation

Validated on 2026-05-28:

- Backend: `python -m pytest -q -p no:cacheprovider` -> 12 passed
- Frontend: `node frontend/node_modules/vitest/vitest.mjs --config frontend/vite.config.ts --run` -> 6 passed
- Frontend typecheck: `node frontend/node_modules/typescript/bin/tsc -b frontend` -> passed
- Frontend build: `node frontend/node_modules/vite/bin/vite.js build --config frontend/vite.config.ts` -> passed
- ESP32 firmware: `python -m platformio run -d esp32` with `PLATFORMIO_CORE_DIR` set to `D:\AI workspace\PixelLimit\pio-core` -> SUCCESS
