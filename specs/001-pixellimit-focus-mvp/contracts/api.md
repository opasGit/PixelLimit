# API Contract: PixelLimit Backend

**Base URL**: `http://localhost:8000`
**Version**: v1 (MVP)
**Format**: JSON (Content-Type: application/json)

---

## GET /health

ตรวจสอบว่า backend ทำงานอยู่

**Response 200**:
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

---

## GET /status

ดึงสถานะ usage ของ providers ทั้งหมด

**Response 200**:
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
    },
    {
      "id": "codex",
      "displayName": "CODEX",
      "usagePercent": 82,
      "limit": 500,
      "remaining": 90,
      "resetTime": "2026-05-29T00:00:00Z",
      "updatedAt": "2026-05-28T11:30:00Z",
      "status": "warning"
    },
    {
      "id": "gemini",
      "displayName": "GEMINI",
      "usagePercent": 12,
      "limit": 2000,
      "remaining": 1760,
      "resetTime": null,
      "updatedAt": "2026-05-28T10:00:00Z",
      "status": "normal"
    }
  ],
  "serverTime": "2026-05-28T13:00:00Z",
  "connectionMode": "wifi"
}
```

**หมายเหตุ**: `status` คำนวณโดย backend ก่อนส่ง — client ไม่ต้องคำนวณเอง

---

## PUT /providers/{providerId}

แก้ไข usage data ของ provider ที่ระบุ

**Path parameter**: `providerId` = `claude` | `codex` | `gemini`

**Request body** (ส่งเฉพาะ field ที่ต้องการแก้ไข):
```json
{
  "usagePercent": 90,
  "limit": 1000,
  "remaining": 100,
  "resetTime": "2026-05-29T00:00:00Z"
}
```

**Response 200** (ส่งคืน provider ที่ update แล้ว):
```json
{
  "id": "claude",
  "displayName": "CLAUDE",
  "usagePercent": 90,
  "limit": 1000,
  "remaining": 100,
  "resetTime": "2026-05-29T00:00:00Z",
  "updatedAt": "2026-05-28T13:05:00Z",
  "status": "warning"
}
```

**Response 404**:
```json
{ "detail": "Provider 'unknown' not found" }
```

**Response 422** (validation error):
```json
{ "detail": "usagePercent must be between 0 and 100" }
```

---

## POST /serial/push

สั่งให้ backend ส่งข้อมูลผ่าน USB Serial ทันที (trigger manual push)

**Request body**: ไม่ต้องส่ง body

**Response 200**:
```json
{ "pushed": true, "bytes": 142 }
```

**Response 503** (serial ไม่พร้อม):
```json
{ "detail": "Serial port not available" }
```

---

## Serial Output Format

Backend ส่ง JSON line ผ่าน USB Serial ทุก 10 วินาที (และเมื่อมี update):

```
{"providers":[{"id":"claude","pct":45,"rem":550,"st":"N"},{"id":"codex","pct":82,"rem":90,"st":"W"},{"id":"gemini","pct":12,"rem":1760,"st":"N"}],"ts":1748433600}\n
```

| Field | Type | คำอธิบาย |
|-------|------|----------|
| `id` | string | provider id |
| `pct` | int | usage percent 0–100 |
| `rem` | int | remaining |
| `st` | string | `N`=normal, `W`=warning, `C`=critical, `X`=offline |
| `ts` | int | Unix timestamp |

**Baud rate**: 115200
**Delimiter**: `\n` (newline)
