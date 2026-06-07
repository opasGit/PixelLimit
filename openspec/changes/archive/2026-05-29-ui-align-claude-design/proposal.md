## Why

MVP ถูก implement ครบแล้ว แต่ frontend UI ยังไม่ตรงกับ `design-reference/` ซึ่งเป็น visual source of truth — ขาด screen mode selector, mascot mood system, brand color tinting, และ palette switcher ที่ออกแบบไว้ การ align UI ให้ตรงกับ reference จะทำให้ frontend สื่อสารข้อมูล AI usage ได้ครบถ้วนและ on-brand ก่อน ship

## What Changes

- **ตัด Custom provider ออก** — ลบ UI ที่อนุญาตให้เพิ่ม/แก้ไข provider เอง แทนด้วย fixed list: CLAUDE, CODEX, GEMINI
- **เพิ่ม Screen Mode Selector** — เลือกได้ 3 layout: Mascot Hero, Dashboard List, Landscape Stats
- **Mascot mood system** — mascot แสดง 5 mood states ตาม usage % (happy / chill / tired / worried / dead) พร้อม 2-frame idle animation
- **Provider brand colors** — ใน Full Color palette, mascot body และ progress bar fill เปลี่ยนสีตาม active provider (CLAUDE = coral `#D97757`, CODEX = teal `#10A37F`, GEMINI = blue `#4285F4`)
- **Dashboard List brand bar** — แต่ละ provider row มีแถบสีแบรนด์ด้านซ้าย
- **Palette system** — Default Full Color; retro palettes (Game Boy, PICO-8, NES, Mono) เลือกได้ใน Tweaks panel

## Capabilities

### New Capabilities

- `fixed-provider-list`: hardcoded CLAUDE/CODEX/GEMINI พร้อม brand colors ครบชุด (color, colorDark, colorLight)
- `screen-mode-selector`: เลือก 3 layouts — Mascot Hero, Dashboard List, Landscape Stats
- `mascot-mood-system`: 5 mood states ตาม % threshold (75/50/25/10) + 2-frame idle animation
- `provider-color-system`: mascot body, progress bar fill, Dashboard brand bar ตาม active provider ใน Full Color mode
- `palette-system`: Full Color (default) + 4 retro palettes ใน Tweaks

### Modified Capabilities

<!-- ไม่มี existing openspec specs -->

## Impact

- **แก้ไข**: `frontend/src/components/` — DashboardPage, DevicePreview, MascotMood, PixelProgressBar, ProviderStatusCard, ProviderStatusRow
- **เพิ่ม**: component และ lib ใหม่ใน `frontend/src/`
- **ลบ**: UI ส่วน custom provider management
- **ไม่แตะ**: `backend/`, `esp32/`, `design-reference/`
