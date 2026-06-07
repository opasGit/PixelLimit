## Context

PixelLimit MVP implement ครบแล้ว — backend FastAPI + frontend React/MUI + ESP32 ทำงานได้ แต่ frontend ยังไม่ตรงกับ `design-reference/` ในส่วน:

- `MascotMood` ใช้ `ProviderStatus` (normal/warning/critical/offline) แทน pct-based mood 5 states
- `PixelProgressBar` ใช้ status colors แทน provider brand colors
- ไม่มี screen mode selector
- ไม่มี palette system
- `ProviderStatusRow` ไม่มีแถบสีแบรนด์ด้านซ้าย

Backend types และ API contract ไม่เปลี่ยน (`ProviderId`, `ProviderStatus`, `Provider` interface คงเดิม)

## Goals / Non-Goals

**Goals:**
- เพิ่ม lib layer สำหรับ provider colors, palette tokens, และ mascot mood utilities
- Refactor `MascotMood` ให้ใช้ pct-based mood (5 states) พร้อม 2-frame idle animation
- Refactor `PixelProgressBar` ให้รับ `brandColor` แทน `status`
- เพิ่ม `ScreenModeSelector` component และ state ใน `DashboardPage`
- Refactor `ProviderStatusRow` ให้มีแถบสีแบรนด์ด้านซ้าย
- เพิ่ม Palette selector ใน Tweaks area (หรือ settings panel) ใน `DashboardPage`

**Non-Goals:**
- ไม่แก้ backend, ESP32, หรือ `design-reference/`
- ไม่เปลี่ยน API contract หรือ type definitions ของ `Provider`/`SystemStatus`
- ไม่เพิ่ม authentication หรือ cloud features
- ไม่ implement จอ ESP32 จริง — แค่ frontend preview

## Decisions

### D1: แยก lib layer สำหรับ constants และ utilities

สร้าง 3 ไฟล์ใน `frontend/src/lib/`:
- `providers.ts` — PROVIDER_META record: `{ key, name, color, colorDark, colorLight }`
- `palette.ts` — PALETTES record + active palette type; Full Color ใช้ provider brand color เป็น accent
- `mascot.ts` — `getMood(pct)` function + mood threshold constants + MASCOT_FRAMES data (porting จาก `design-reference/pixel.jsx`)

**Rationale**: แยก pure data/logic ออกจาก components ทำให้ test ง่าย และ reuse ได้ใน multiple screens

### D2: MascotMood รับ `pct` + `providerKey` แทน `status`

```typescript
// เดิม
MascotMood({ status: ProviderStatus, size })

// ใหม่
MascotMood({ pct: number, providerKey: ProviderId, palette: PaletteKey, size })
```

Mood derive จาก `getMood(pct)` → happy/chill/tired/worried/dead
ใน Full Color mode, mascot body color (B/L/D tokens) ถูก override ด้วย provider brand colors

**Rationale**: ตรงกับ design reference ที่ mood track % เหลือ ไม่ใช่ status string

### D3: PixelProgressBar รับ `brandColor` string แทน `status`

```typescript
// เดิม
PixelProgressBar({ percent, status: ProviderStatus, height })

// ใหม่
PixelProgressBar({ percent, brandColor: string, height })
```

**Rationale**: Progress bar ควรสีแบรนด์ provider ไม่ใช่ severity indicator

### D4: DashboardPage จัดการ screenMode + palette state

เพิ่ม state:
```typescript
const [screenMode, setScreenMode] = useState<ScreenMode>('mascot-hero');
const [paletteKey, setPaletteKey] = useState<PaletteKey>('color');
```

`ScreenModeSelector` เป็น component แยกรับ `value` + `onChange`

**Rationale**: Single source of truth อยู่ที่ DashboardPage — ไม่ต้องใช้ context/store สำหรับ MVP scope

### D5: Active provider = provider ที่มี usagePercent สูงสุด

ใน Full Color mode, "active provider" สำหรับ Mascot Hero screen = provider ที่ใช้ % มากสุด
Dashboard List แสดงสีแบรนด์ของแต่ละ provider แยกกัน

**Rationale**: สอดคล้อง design reference ที่ mascot tint ตาม active provider; ใน MVP ไม่มี explicit selection

## Risks / Trade-offs

- **MascotMood API break** → Migration: DashboardPage เป็น caller เดียว แก้ที่เดียวจบ
- **PixelProgressBar API break** → Migration: ProviderStatusCard + ProviderStatusRow เป็น callers แก้ทั้งสองที่
- **MASCOT_FRAMES porting** — ต้อง port pixel art data จาก design-reference/pixel.jsx เข้า TypeScript โดยไม่แก้ต้นฉบับ → Copy เป็น const ใน `frontend/src/lib/mascot.ts`
- **Palette state ใน DashboardPage** — ถ้าอนาคตต้องการ persist ใช้ localStorage ได้ภายหลัง (out of scope)
