## ADDED Requirements

### Requirement: PALETTES constants ใน lib
ระบบ SHALL มี PALETTES record ใน `frontend/src/lib/palette.ts` ที่ port จาก `design-reference/pixel.jsx` — keys: color, gameboy, pico8, nes, mono

#### Scenario: PALETTES ครบ
- **WHEN** import PALETTES จาก `lib/palette.ts`
- **THEN** มี 5 keys: color, gameboy, pico8, nes, mono — แต่ละ key มี bg, fg, accent, danger, mascot tokens ครบ

### Requirement: Default palette เป็น Full Color
ระบบ SHALL default paletteKey เป็น `'color'` (Full Color) เมื่อเปิด DashboardPage

#### Scenario: Default palette
- **WHEN** เปิด DashboardPage ครั้งแรก
- **THEN** paletteKey = 'color' และ components ใช้ Full Color palette

### Requirement: Palette selector ใน Tweaks / settings area
ระบบ SHALL มี UI ให้เลือก palette ได้ 5 options: Full Color, Game Boy, PICO-8, NES, Mono

#### Scenario: เลือก retro palette
- **WHEN** ผู้ใช้เลือก 'gameboy'
- **THEN** paletteKey เปลี่ยนเป็น 'gameboy' และ MascotMood ใช้ Game Boy color tokens

#### Scenario: Full Color ใช้ provider brand colors
- **WHEN** paletteKey = 'color'
- **THEN** mascot accent color = active provider's color

#### Scenario: Retro palette ใช้ canonical colors
- **WHEN** paletteKey = 'gameboy' | 'pico8' | 'nes' | 'mono'
- **THEN** mascot และ UI ใช้ canonical palette ไม่ mix กับ provider brand colors
