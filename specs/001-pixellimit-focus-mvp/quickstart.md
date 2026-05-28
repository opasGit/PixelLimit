# Quickstart: PixelLimit Focus MVP

## Requirements

- Python 3.11+
- Node.js 18+
- PlatformIO CLI for ESP32 firmware builds/uploads
- ESP32 + ILI9341 TFT display for hardware validation

## 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Check the API:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/status
```

Run tests:

```bash
python -m pytest -q -p no:cacheprovider
```

## 2. Frontend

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

## 3. ESP32 USB Serial Mode

Set `esp32/src/config.h`:

```cpp
#define CONNECTION_MODE CONNECTION_MODE_SERIAL
```

Build or upload:

```bash
cd esp32
pio run
pio run --target upload
```

Set the backend serial port:

```bash
set PIXELLIMIT_SERIAL_PORT=COM5
set PIXELLIMIT_SERIAL_BAUD=115200
```

Push data:

```bash
curl -X POST http://localhost:8000/serial/push
```

## 4. ESP32 Wi-Fi Mode

Set `esp32/src/config.h`:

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

Build or upload:

```bash
cd esp32
pio run
pio run --target upload
```

## 5. Manual Usage Update

```bash
curl -X PUT http://localhost:8000/providers/claude ^
  -H "Content-Type: application/json" ^
  -d "{\"usagePercent\":75,\"remaining\":250}"
```

The backend updates `backend/data/providers.json`; the dashboard and ESP32 clients read from backend state.

## 6. E2E Checklists

- `docs/e2e-web-dashboard.md`
- `docs/e2e-serial-mode.md`
- `docs/e2e-wifi-mode.md`
- `docs/sample-serial-payloads.md`
