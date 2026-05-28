# E2E Checklist: Wi-Fi Mode

Use this checklist to validate the wireless ESP32 path:

Backend JSON source of truth -> `GET /status` over Wi-Fi -> ESP32 Wi-Fi client -> LVGL display.

## Prerequisites

- Backend machine and ESP32 are on the same local network
- Backend dependencies installed from `backend/requirements.txt`
- ESP32 firmware uploaded with `CONNECTION_MODE` set to `CONNECTION_MODE_WIFI` in `esp32/src/config.h`
- `WIFI_SSID`, `WIFI_PASSWORD`, `API_HOST`, and `API_PORT` configured in `esp32/src/config.h`

Example config:

```cpp
#define CONNECTION_MODE CONNECTION_MODE_WIFI
#define WIFI_SSID "your-wifi"
#define WIFI_PASSWORD "your-password"
#define API_HOST "192.168.1.100"
#define API_PORT 8000
```

## Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Firmware Build Check

```bash
$env:PLATFORMIO_CORE_DIR="D:\AI workspace\PixelLimit\pio-core"
python -m platformio run -d "D:\AI workspace\PixelLimit\esp32"
```

Last verified result: PlatformIO build completed with exit code 0. Warnings about `lv_conf.h` and missing `TOUCH_CS` were emitted, but they did not fail the build.

## Checklist

- [ ] Backend is reachable from another device on `http://<API_HOST>:8000/status`
- [ ] ESP32 serial monitor shows `PixelLimit Wi-Fi mode ready`
- [ ] ESP32 connects to Wi-Fi within 15 seconds
- [ ] ESP32 polls `GET /status` about every 10 seconds
- [ ] ESP32 TFT shows CLAUDE, CODEX, GEMINI rows
- [ ] Changing provider usage through `PUT /providers/{id}` appears on the ESP32 after the next poll
- [ ] Warning and critical states render with the expected color and mascot fallback
- [ ] Unreachable backend leaves the display in an offline/not-live state on the next failed poll

## Manual Commands

```bash
curl http://localhost:8000/status
curl http://<API_HOST>:8000/status
curl -X PUT http://localhost:8000/providers/gemini ^
  -H "Content-Type: application/json" ^
  -d "{\"usagePercent\":97,\"remaining\":60}"
```

## Expected API Shape

```json
{
  "providers": [
    {
      "id": "claude",
      "displayName": "CLAUDE",
      "usagePercent": 45,
      "limit": 1000,
      "remaining": 550,
      "resetTime": "2026-05-29T00:00:00Z",
      "updatedAt": "2026-05-28T12:00:00Z",
      "status": "normal"
    }
  ],
  "serverTime": "2026-05-28T13:00:00Z",
  "connectionMode": "wifi"
}
```

## Pass Criteria

Wi-Fi mode passes when ESP32 updates all three provider rows from backend `/status` without USB serial data input.

## Last Validation

Validated on 2026-05-28:

- PlatformIO firmware build completed successfully with `PLATFORMIO_CORE_DIR` set to `D:\AI workspace\PixelLimit\pio-core`
- Backend `/status` tests are included in the backend test suite
- ESP32 Wi-Fi client compile path passed as part of the PlatformIO build
