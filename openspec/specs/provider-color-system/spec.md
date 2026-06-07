## ADDED Requirements

### Requirement: PixelProgressBar ใช้ brandColor แทน status color
PixelProgressBar SHALL รับ prop `brandColor: string` แทน `status: ProviderStatus` เพื่อ fill สีแบรนด์ของ provider

#### Scenario: Progress bar สีแบรนด์
- **WHEN** render PixelProgressBar ของ provider claude (color=#D97757)
- **THEN** filled cells ใช้สี #D97757 (coral)

#### Scenario: Progress bar สี codex
- **WHEN** render PixelProgressBar ของ provider codex (color=#10A37F)
- **THEN** filled cells ใช้สี #10A37F (teal)

### Requirement: Dashboard List brand bar ด้านซ้าย
ProviderStatusRow SHALL แสดงแถบสีแบรนด์ความกว้าง 4px ด้านซ้ายของ row

#### Scenario: Brand bar render
- **WHEN** render ProviderStatusRow ของ gemini (color=#4285F4)
- **THEN** มี vertical bar สี #4285F4 ความกว้าง 4px ที่ด้านซ้าย row

### Requirement: Mascot body tint ตาม active provider ใน Full Color mode
ใน Full Color palette, mascot B/L/D color tokens SHALL ถูก override ด้วย active provider brand colors

#### Scenario: Mascot tint claude
- **WHEN** palette = 'color' และ active provider = claude
- **THEN** mascot token B = #D97757, L = #F4B89E, D = #8B4A36

#### Scenario: Retro palette ไม่ tint
- **WHEN** palette = 'gameboy'
- **THEN** mascot B/L/D ใช้ canonical Game Boy colors ไม่เปลี่ยนตาม provider
