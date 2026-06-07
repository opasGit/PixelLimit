## 1. Lib Layer

- [x] 1.1 สร้าง `frontend/src/lib/providers.ts` — PROVIDER_META record สำหรับ claude/codex/gemini พร้อม color/colorDark/colorLight
- [x] 1.2 สร้าง `frontend/src/lib/palette.ts` — PALETTES record (color, gameboy, pico8, nes, mono), PaletteKey type, และ getActivePalette(key, providerColor) function
- [x] 1.3 สร้าง `frontend/src/lib/mascot.ts` — port MASCOT_FRAMES จาก design-reference, getMood(pct) function, และ usePixelFrame hook

## 2. PixelProgressBar Refactor

- [x] 2.1 เปลี่ยน prop `status: ProviderStatus` → `brandColor: string` ใน PixelProgressBar
- [x] 2.2 อัปเดต ProviderStatusCard ให้ส่ง `brandColor={PROVIDER_META[provider.id].color}` แทน `status`
- [x] 2.3 อัปเดต ProviderStatusRow ให้ส่ง `brandColor` แทน `status`
- [x] 2.4 อัปเดต test ของ PixelProgressBar ให้ตรงกับ interface ใหม่

## 3. MascotMood Refactor

- [x] 3.1 เปลี่ยน MascotMood props จาก `status: ProviderStatus` → `pct: number, providerKey: ProviderId, paletteKey: PaletteKey`
- [x] 3.2 Implement pixel art SVG rendering ใน MascotMood ด้วย MASCOT_FRAMES + palette tokens
- [x] 3.3 Implement 2-frame idle animation ใน MascotMood ด้วย usePixelFrame hook
- [x] 3.4 ใน Full Color mode, override mascot B/L/D tokens ด้วย provider brand colors

## 4. ProviderStatusRow Brand Bar

- [x] 4.1 เพิ่ม Box แถบสีแบรนด์ความกว้าง 4px ด้านซ้ายของ ProviderStatusRow โดยดึงสีจาก PROVIDER_META

## 5. Screen Mode Selector

- [x] 5.1 สร้าง `frontend/src/components/ScreenModeSelector.tsx` — ToggleButton group สำหรับ mascot-hero / dashboard-list / landscape-stats
- [x] 5.2 เพิ่ม `screenMode` state ใน DashboardPage (default: 'mascot-hero')
- [x] 5.3 Render Mascot Hero layout เมื่อ screenMode = 'mascot-hero' (MascotMood ขนาด lg + active provider info)
- [x] 5.4 Render Dashboard List layout เมื่อ screenMode = 'dashboard-list' (ProviderStatusRow stack)
- [x] 5.5 Render Landscape Stats layout เมื่อ screenMode = 'landscape-stats' (ProviderStatusCard 3-column grid)

## 6. Palette System

- [x] 6.1 สร้าง `frontend/src/components/PaletteSelector.tsx` — Select/ToggleButton สำหรับ 5 palettes
- [x] 6.2 เพิ่ม `paletteKey` state ใน DashboardPage (default: 'color')
- [x] 6.3 ส่ง paletteKey ลงไปยัง MascotMood และ components ที่ต้องการ palette

## 7. DashboardPage Integration

- [x] 7.1 เพิ่ม active provider logic ใน DashboardPage (provider ที่มี usagePercent สูงสุด)
- [x] 7.2 วาง ScreenModeSelector และ PaletteSelector ใน DashboardPage header/toolbar area
- [x] 7.3 ลบ UI ส่วน custom provider management ออก (ถ้ามี)
- [x] 7.4 ตรวจสอบ TypeScript types ครบถ้วน — ไม่มี `any` ใน lib และ components ใหม่
