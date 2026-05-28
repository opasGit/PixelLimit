# แผนการพัฒนา: PixelLimit Focus MVP

**Branch**: `001-pixellimit-focus-mvp` | **วันที่**: 2026-05-28 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification สำหรับระบบแสดงสถานะ AI tool usage บน ESP32 display

---

## สรุป

PixelLimit Focus MVP เป็นระบบ 3-tier สำหรับแสดงสถานะ usage ของ CLAUDE, CODEX, GEMINI บนจอ ESP32 TFT ขนาด 2.4–2.8 นิ้ว โดยมี:
- **Backend** (FastAPI) เป็น source of truth เก็บข้อมูลด้วย JSON file
- **Frontend** (React + MUI) เป็น dashboard สำหรับดูและแก้ไขค่า usage
- **ESP32** (Arduino + LVGL) เป็น display client รับข้อมูลผ่าน Wi-Fi หรือ USB Serial

Version แรกใช้ manual input และ mock data — ยังไม่มีการ intercept API จริง

---

## Technical Context

**ภาษา/Version**:
- Backend: Python 3.11
- Frontend: TypeScript + React 18 + Vite 5
- ESP32: C++ (Arduino framework)

**Primary Dependencies**:
- Backend: FastAPI, Uvicorn, Pydantic, pyserial
- Frontend: React, MUI v5, Vite, Axios
- ESP32: LVGL v8, TFT_eSPI, ArduinoJson, WiFi (built-in)

**Storage**: JSON file (`backend/data/providers.json`) — ไม่ต้องการ database สำหรับ MVP

**Testing**:
- Backend: pytest
- Frontend: Vitest + React Testing Library
- ESP32: Manual testing บนบอร์ดจริง

**Target Platform**: Mac/PC (backend + frontend) + ESP32 + TFT ILI9341 (esp32)

**Project Type**: IoT dashboard + local REST API service

**Performance Goals**:
- API response < 500ms
- Display refresh 1Hz (ทุก 10 วินาที)
- ESP32 RAM usage < 200KB (LVGL heap)

**Constraints**:
- Local only — ไม่มี cloud
- ไม่มี authentication ใน MVP
- ESP32 flash จำกัด — UI ต้องเรียบง่าย

**Scale**: 3 providers, 1 user, local machine

---

## Constitution Check

Constitution ยังเป็น template (ไม่ได้ตั้งค่าจริง) — ใช้ project-specific guidelines แทน:

| Gate | สถานะ | หมายเหตุ |
|------|--------|----------|
| Backend เป็น source of truth | ✅ PASS | ESP32 อ่านจาก API เท่านั้น |
| ESP32 เป็น display client เท่านั้น | ✅ PASS | ไม่มี state บน ESP32 |
| design-reference เป็น read-only | ✅ PASS | สร้าง component ใหม่ใน `frontend/src/` |
| ไม่มี API interception ใน MVP | ✅ PASS | ใช้ manual input |
| Local เท่านั้น | ✅ PASS | ไม่มี cloud dependency |

---

## โครงสร้าง Project

### เอกสาร Feature นี้

```
specs/001-pixellimit-focus-mvp/
├── plan.md           # ไฟล์นี้
├── research.md       # Phase 0: การตัดสินใจด้าน tech
├── data-model.md     # Phase 1: Data model และ interfaces
├── quickstart.md     # Phase 1: คู่มือรันระบบ
├── contracts/
│   └── api.md        # Phase 1: API contract
└── tasks.md          # Phase 2: สร้างด้วย /speckit-tasks
```

### Source Code (project root)

```
pixellimit/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── models.py                # Pydantic models
│   ├── api/
│   │   └── providers.py         # Provider endpoints
│   ├── serial_output.py         # USB Serial push logic
│   ├── data/
│   │   └── providers.json       # Mock data (source of truth)
│   ├── tests/
│   │   ├── test_status.py
│   │   └── test_providers.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DashboardPage.tsx      # หน้าหลัก
│   │   │   ├── ProviderStatusCard.tsx # Card แสดงสถานะ provider
│   │   │   ├── ProviderStatusRow.tsx  # แถวแสดงชื่อ + bar + status
│   │   │   ├── PixelProgressBar.tsx   # Progress bar แบบ pixel style
│   │   │   ├── DevicePreview.tsx      # จำลองจอ ESP32
│   │   │   ├── MascotMood.tsx         # Mascot แสดง mood ตาม status
│   │   │   ├── ConnectionModeBadge.tsx# Badge แสดง Wi-Fi / Serial
│   │   │   └── UsageEditForm.tsx      # Form แก้ไข usage
│   │   ├── services/
│   │   │   └── api.ts                 # Axios API client
│   │   ├── types/
│   │   │   └── provider.ts            # TypeScript interfaces
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── esp32/
│   ├── src/
│   │   ├── main.cpp               # Setup + loop
│   │   ├── config.h               # CONNECTION_MODE, WIFI_SSID, etc.
│   │   ├── wifi_client.h/.cpp     # GET /status ผ่าน HTTP
│   │   ├── serial_parser.h/.cpp   # Parse JSON จาก Serial
│   │   └── display_ui.h/.cpp      # LVGL UI: 3 provider rows
│   └── platformio.ini
│
└── design-reference/  # READ-ONLY — ห้ามแก้ไข
    ├── ESP32 AI Rate Limit Display.html
    ├── screens.jsx
    ├── app.jsx
    ├── pixel.jsx
    ├── device.jsx
    ├── tweaks-panel.jsx
    └── design-canvas.jsx
```

---

## Design Reference Migration Plan

| ไฟล์ | บทบาท | การใช้งาน | Component ที่สร้าง |
|------|--------|-----------|-------------------|
| `ESP32 AI Rate Limit Display.html` | Layout reference หลัก | ดู overall layout และ color scheme | — (reference only) |
| `screens.jsx` | Screen flow reference | ดู state + screen transitions | — (reference only) |
| `app.jsx` | App structure reference | ดู routing/context pattern | `App.tsx` (ดัดแปลง) |
| `pixel.jsx` | Component reference | Progress bar แบบ pixel | `PixelProgressBar.tsx` |
| `device.jsx` | Component reference | ESP32 device mockup | `DevicePreview.tsx` |
| `tweaks-panel.jsx` | Component reference | Form controls | `UsageEditForm.tsx` |
| `design-canvas.jsx` | Layout reference | Dashboard canvas | `DashboardPage.tsx` |

**กฎสำคัญ**:
- ห้ามแก้ไขไฟล์ใน `design-reference/`
- ให้ refactor logic เป็น component ใหม่ที่ clean ใน `frontend/src/components/`
- คง design direction: pixel display style, device mockup, progress bar, compact display

---

## API Design

### Endpoints

| Method | Path | คำอธิบาย |
|--------|------|----------|
| GET | `/health` | ตรวจสอบ backend |
| GET | `/status` | ดึงสถานะ providers ทั้งหมด |
| PUT | `/providers/{providerId}` | แก้ไข usage ของ provider |
| POST | `/serial/push` | trigger ส่งข้อมูลผ่าน Serial ทันที |

รายละเอียดครบใน [contracts/api.md](./contracts/api.md)

---

## Serial Message Format

```json
{"providers":[{"id":"claude","pct":45,"rem":550,"st":"N"},{"id":"codex","pct":82,"rem":90,"st":"W"},{"id":"gemini","pct":12,"rem":1760,"st":"N"}],"ts":1748433600}
```

- Baud rate: 115200
- Delimiter: `\n`
- ส่งทุก 10 วินาที หรือเมื่อมี update

---

## Status Rules

| เงื่อนไข | สถานะ | สี | Mascot |
|---------|-------|-----|--------|
| usagePercent < 80 | normal | เขียว | happy/calm |
| 80 ≤ usagePercent < 95 | warning | เหลือง | alert/concerned |
| usagePercent ≥ 95 | critical | แดง | urgent/shocked |
| ไม่มีข้อมูล | offline | เทา | sleeping |

---

## ESP32 Module Structure

```
main.cpp
├── setup()
│   ├── Serial.begin(115200)
│   ├── TFT init (TFT_eSPI)
│   ├── LVGL init
│   ├── display_ui::init()
│   └── [mode] wifi_client::connect() หรือ serial_parser::init()
└── loop()
    ├── [wifi] wifi_client::fetchIfDue()    // ทุก 10 วิ
    ├── [serial] serial_parser::readLine()  // non-blocking
    └── lv_timer_handler()                  // LVGL tick

display_ui.h
├── init()           // สร้าง LVGL objects
├── update(data)     // อัปเดต labels + bars + mascot
└── [private] 3x provider rows + mascot icon

wifi_client.h
├── connect()
├── fetchIfDue()     // GET /status
└── parseResponse()  // map JSON → ProviderData[]

serial_parser.h
├── init()
├── readLine()       // อ่าน non-blocking
└── parse(line)      // map JSON → ProviderData[]
```

---

## Implementation Phases

### Phase A: Backend Foundation
1. สร้าง FastAPI project structure
2. สร้าง `providers.json` mock data
3. Implement `GET /status` + `GET /health`
4. Implement `PUT /providers/{id}`
5. เขียน pytest สำหรับ endpoints หลัก

### Phase B: Frontend Dashboard
1. สร้าง Vite + React + MUI project
2. สร้าง API service (`services/api.ts`)
3. สร้าง TypeScript interfaces
4. สร้าง `ProviderStatusRow` + `PixelProgressBar`
5. สร้าง `DashboardPage` แสดง 3 providers
6. สร้าง `UsageEditForm` + connect กับ `PUT /providers/{id}`
7. สร้าง `MascotMood` component
8. สร้าง `DevicePreview` จำลองจอ ESP32
9. สร้าง `ConnectionModeBadge`

### Phase C: ESP32 Display Client
1. ตั้งค่า PlatformIO + LVGL + TFT_eSPI
2. สร้าง `config.h`
3. สร้าง `display_ui` — LVGL layout 3 provider rows
4. Implement `wifi_client` — GET /status ทุก 10 วิ
5. Implement `serial_parser` — parse JSON line
6. ทดสอบ Wi-Fi mode บนบอร์ดจริง
7. ทดสอบ USB Serial mode

### Phase D: Integration
1. ทดสอบ Backend + Frontend ครบ flow
2. Implement `POST /serial/push` + `serial_output.py`
3. ทดสอบ ESP32 Wi-Fi + Backend
4. ทดสอบ ESP32 Serial + Backend
5. ทดสอบ status transitions (normal → warning → critical)

---

## Complexity Tracking

ไม่มี violation จาก constitution — architecture ตรงไปตรงมา

---

## อ้างอิง

- [research.md](./research.md) — การตัดสินใจด้าน tech stack
- [data-model.md](./data-model.md) — Data model และ interfaces
- [contracts/api.md](./contracts/api.md) — API contract สมบูรณ์
- [quickstart.md](./quickstart.md) — คู่มือรันระบบ
