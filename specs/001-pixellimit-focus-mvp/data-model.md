# Data Model: PixelLimit Focus MVP

**Branch**: `001-pixellimit-focus-mvp` | **วันที่**: 2026-05-28

---

## Entities หลัก

### 1. Provider

แทนสถานะ usage ของ AI provider หนึ่งตัว

```typescript
interface Provider {
  id: "claude" | "codex" | "gemini";   // identifier ไม่เปลี่ยน
  displayName: string;                  // "CLAUDE" | "CODEX" | "GEMINI"
  usagePercent: number;                 // 0–100
  limit: number;                        // จำนวน unit สูงสุด (tokens / requests / etc.)
  remaining: number;                    // คงเหลือ
  resetTime: string | null;             // ISO 8601 หรือ null ถ้าไม่ทราบ
  updatedAt: string;                    // ISO 8601 เวลาที่ manual update ล่าสุด
  status: "normal" | "warning" | "critical" | "offline"; // คำนวณจาก usagePercent
}
```

**Validation rules**:
- `usagePercent` ต้องอยู่ในช่วง 0–100
- `remaining` ≤ `limit`
- `status` คำนวณ server-side ตาม rules:
  - `usagePercent < 80` → `normal`
  - `80 ≤ usagePercent < 95` → `warning`
  - `usagePercent ≥ 95` → `critical`
  - ไม่มีข้อมูล → `offline`

---

### 2. SystemStatus

สถานะรวมของระบบ (ตอบกลับจาก `GET /status`)

```typescript
interface SystemStatus {
  providers: Provider[];               // เรียงลำดับ: claude, codex, gemini
  serverTime: string;                  // ISO 8601 เวลาปัจจุบันของ backend
  connectionMode: "wifi" | "serial";   // mode ปัจจุบันของ backend
}
```

---

### 3. ProviderUpdateRequest

Payload สำหรับ `PUT /providers/{providerId}`

```typescript
interface ProviderUpdateRequest {
  usagePercent?: number;    // optional — update เฉพาะ field ที่ส่งมา
  limit?: number;
  remaining?: number;
  resetTime?: string | null;
}
```

---

### 4. SerialMessage

Format ที่ backend ส่งผ่าน USB Serial

```typescript
interface SerialMessage {
  providers: SerialProvider[];
  ts: number;   // Unix timestamp (วินาที)
}

interface SerialProvider {
  id: "claude" | "codex" | "gemini";
  pct: number;      // usagePercent (0–100)
  rem: number;      // remaining
  st: string;       // "N" | "W" | "C" | "X"  (normal/warning/critical/offline)
}
```

**Status shortcode** (ประหยัด bytes สำหรับ serial):
- `N` = normal
- `W` = warning
- `C` = critical
- `X` = offline

---

## JSON File Storage Schema

ไฟล์: `backend/data/providers.json`

```json
{
  "providers": {
    "claude": {
      "usagePercent": 45,
      "limit": 1000,
      "remaining": 550,
      "resetTime": "2026-05-29T00:00:00Z",
      "updatedAt": "2026-05-28T12:00:00Z"
    },
    "codex": {
      "usagePercent": 82,
      "limit": 500,
      "remaining": 90,
      "resetTime": "2026-05-29T00:00:00Z",
      "updatedAt": "2026-05-28T11:30:00Z"
    },
    "gemini": {
      "usagePercent": 12,
      "limit": 2000,
      "remaining": 1760,
      "resetTime": null,
      "updatedAt": "2026-05-28T10:00:00Z"
    }
  }
}
```

---

## State Transitions

```
offline ──(data received)──► normal
normal  ──(pct >= 80)──────► warning
warning ──(pct >= 95)──────► critical
warning ──(pct < 80)───────► normal
critical──(pct < 95)───────► warning
any     ──(no data/error)──► offline
```

---

## Frontend Component Props

### ProviderStatusRow
```typescript
interface ProviderStatusRowProps {
  provider: Provider;
  onEdit: (id: string) => void;
}
```

### PixelProgressBar
```typescript
interface PixelProgressBarProps {
  percent: number;    // 0–100
  status: "normal" | "warning" | "critical" | "offline";
  height?: number;    // px, default 8
}
```

### MascotMood
```typescript
interface MascotMoodProps {
  status: "normal" | "warning" | "critical" | "offline";
  size?: "sm" | "md" | "lg";
}
```

### UsageEditForm
```typescript
interface UsageEditFormProps {
  provider: Provider;
  onSave: (id: string, data: ProviderUpdateRequest) => void;
  onCancel: () => void;
}
```
