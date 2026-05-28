# E2E Checklist: USB Serial Mode

Use this checklist to validate the wired ESP32 path:

Backend JSON source of truth -> `/serial/push` -> USB Serial JSON line -> ESP32 serial parser -> LVGL display.

## Prerequisites

- Backend dependencies installed from `backend/requirements.txt`
- ESP32 firmware uploaded with `CONNECTION_MODE` set to `CONNECTION_MODE_SERIAL` in `esp32/src/config.h`
- ESP32 connected by USB and visible as a serial port
- `PIXELLIMIT_SERIAL_PORT` set to the ESP32 port
- Optional: `PIXELLIMIT_SERIAL_BAUD=115200`

Example ports:

```bash
# Windows examples
set PIXELLIMIT_SERIAL_PORT=COM5
set PIXELLIMIT_SERIAL_BAUD=115200

# macOS/Linux examples
export PIXELLIMIT_SERIAL_PORT=/dev/tty.usbserial-0001
export PIXELLIMIT_SERIAL_BAUD=115200
```

## Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Firmware Build Check

```bash
$env:PLATFORMIO_CORE_DIR="D:\AI workspace\PixelLimit\pio-core"
python -m platformio run -d "D:\AI workspace\PixelLimit\esp32"
```

Last verified result: PlatformIO build completed with exit code 0. Warnings about `lv_conf.h` and missing `TOUCH_CS` were emitted, but they did not fail the build.

## Checklist

- [ ] ESP32 serial monitor shows `PixelLimit serial mode ready` after boot
- [ ] Backend starts on `http://localhost:8000`
- [ ] `GET /status` returns exactly three providers: `claude`, `codex`, `gemini`
- [ ] `POST /serial/push` returns `{ "pushed": true, "bytes": ... }`
- [ ] ESP32 serial monitor prints provider rows after `/serial/push`
- [ ] ESP32 TFT shows CLAUDE, CODEX, GEMINI rows
- [ ] Updating `backend/data/providers.json` or calling `PUT /providers/claude` changes the next serial payload
- [ ] Status colors match rules: normal green, warning yellow, critical red, offline gray
- [ ] Mascot fallback changes between `[OK]`, `[!]`, `[!!]`, `[--]`

## Manual Commands

```bash
curl http://localhost:8000/status
curl -X PUT http://localhost:8000/providers/claude ^
  -H "Content-Type: application/json" ^
  -d "{\"usagePercent\":90,\"remaining\":100}"
curl -X POST http://localhost:8000/serial/push
```

## Expected Serial Line

The backend writes compact JSON followed by a newline:

```json
{"providers":[{"id":"claude","pct":90,"rem":100,"st":"W"},{"id":"codex","pct":82,"rem":90,"st":"W"},{"id":"gemini","pct":12,"rem":1760,"st":"N"}],"ts":1779973200}
```

The exact `ts` value changes with backend time.

## Pass Criteria

Serial mode passes when the same provider data is visible in:

- `GET /status`
- the `/serial/push` payload written to the serial port
- the ESP32 serial monitor
- the ESP32 TFT display

## Last Validation

Validated on 2026-05-28:

- PlatformIO firmware build completed successfully with `PLATFORMIO_CORE_DIR` set to `D:\AI workspace\PixelLimit\pio-core`
- Backend tests passed: 12 tests
- Serial payload unit/API tests are included in the backend test suite
