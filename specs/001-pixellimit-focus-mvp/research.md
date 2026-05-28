# การวิจัย: PixelLimit Focus MVP

**Branch**: `001-pixellimit-focus-mvp` | **วันที่**: 2026-05-28

---

## 1. Backend Framework: Python FastAPI

**การตัดสินใจ**: ใช้ FastAPI + Uvicorn
**เหตุผล**: FastAPI รองรับ async, มี auto-generated docs, type hints, และติดตั้งง่ายบน Mac/PC
**ทางเลือกที่พิจารณา**:
- Flask: เรียบง่ายกว่าแต่ไม่มี async นาทีว
- Django: หนักเกินไปสำหรับ MVP

---

## 2. Storage: JSON File

**การตัดสินใจ**: ใช้ JSON file (`data/providers.json`) สำหรับ MVP
**เหตุผล**: ไม่ต้องติดตั้ง DB, อ่าน/เขียนง่าย, เหมาะกับ 3 providers
**ทางเลือกที่พิจารณา**:
- SQLite: ดีกว่าสำหรับ production แต่ over-engineer สำหรับ MVP
- In-memory: ข้อมูลหายเมื่อ restart

**Schema เริ่มต้น**:
```json
{
  "providers": {
    "claude": {
      "usagePercent": 45,
      "limit": 100,
      "remaining": 55,
      "resetTime": "2026-05-29T00:00:00Z",
      "updatedAt": "2026-05-28T12:00:00Z"
    },
    "codex": { ... },
    "gemini": { ... }
  }
}
```

---

## 3. Serial Communication Format

**การตัดสินใจ**: ส่ง JSON line บน USB Serial ด้วย newline delimiter
**เหตุผล**: ESP32 parse JSON ง่าย, human-readable สำหรับ debug

**Format**:
```
{"providers":[{"id":"claude","pct":45,"rem":55,"status":"normal"},{"id":"codex","pct":82,"rem":18,"status":"warning"},{"id":"gemini","pct":97,"rem":3,"status":"critical"}]}\n
```

**Baud rate**: 115200
**Interval**: ส่งทุก 10 วินาที หรือเมื่อมี update

---

## 4. Frontend Stack: React + Vite + MUI

**การตัดสินใจ**: React 18 + Vite + MUI v5 + TypeScript
**เหตุผล**: MUI มี component พร้อมใช้, Vite เร็ว, TypeScript ป้องกัน type error

---

## 5. ESP32 Connection Modes

**การตัดสินใจ**: รองรับ 2 modes แยกกัน ควบคุมด้วย `#define` ใน `config.h`
**เหตุผล**: ง่ายต่อการสลับโหมด, ไม่ต้องรัน 2 threads พร้อมกันใน MVP

```cpp
// config.h
#define CONNECTION_MODE WIFI  // หรือ SERIAL
```

---

## 6. LVGL Version สำหรับ ESP32

**การตัดสินใจ**: LVGL v8 + Arduino ESP32 + TFT_eSPI driver
**เหตุผล**: LVGL v8 มี documentation ครบ, TFT_eSPI รองรับจอ ILI9341 (2.4/2.8 นิ้ว)
**PlatformIO library**:
- `lvgl/lvgl@^8.3.0`
- `bodmer/TFT_eSPI@^2.5.0`

---

## 7. Status Rules

| เงื่อนไข | สถานะ |
|---------|-------|
| usagePercent < 80 | normal |
| usagePercent >= 80 และ < 95 | warning |
| usagePercent >= 95 | critical |
| ไม่มีข้อมูล / backend offline | offline |

---

## 8. Design Reference Migration

เนื่องจากไฟล์ `design-reference/` จะถูกสร้างในภายหลัง (จาก claude.ai/design) ให้ใช้ guidelines นี้:

| ไฟล์ | บทบาท | การใช้งาน |
|------|--------|-----------|
| `ESP32 AI Rate Limit Display.html` | Layout reference หลัก | ดูโครงสร้าง overall layout |
| `screens.jsx` | Screen flow reference | ดู state transitions |
| `app.jsx` | App structure reference | ดู routing และ context |
| `pixel.jsx` | Component reference | Refactor เป็น `PixelProgressBar` |
| `device.jsx` | Component reference | Refactor เป็น `DevicePreview` |
| `tweaks-panel.jsx` | Component reference | Refactor เป็น `UsageEditForm` |
| `design-canvas.jsx` | Layout reference | ดู canvas/container structure |

**กฎ**: ห้ามแก้ไขไฟล์ใน `design-reference/` — สร้าง component ใหม่ใน `frontend/src/components/`

---

## 9. Mascot Mood Mapping

| สถานะ | Mascot Mood | ESP32 fallback |
|-------|-------------|----------------|
| normal | happy / calm | 😊 หรือ `[OK]` |
| warning | alert / concerned | ⚠️ หรือ `[!]` |
| critical | urgent / shocked | 🚨 หรือ `[!!]` |
| offline | inactive / sleeping | 💤 หรือ `[--]` |
