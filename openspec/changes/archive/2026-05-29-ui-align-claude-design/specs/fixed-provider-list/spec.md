## ADDED Requirements

### Requirement: Provider metadata constants
ระบบ SHALL มี hardcoded provider metadata สำหรับ CLAUDE, CODEX, GEMINI ใน `frontend/src/lib/providers.ts` โดยแต่ละ entry มี `key`, `name`, `color`, `colorDark`, `colorLight`

#### Scenario: Provider metadata ครบถ้วน
- **WHEN** import PROVIDER_META จาก `lib/providers.ts`
- **THEN** มี 3 entries: claude (coral `#D97757`), codex (teal `#10A37F`), gemini (blue `#4285F4`)

#### Scenario: ไม่มี provider นอก fixed list
- **WHEN** render ProviderStatusCard หรือ ProviderStatusRow
- **THEN** ไม่มี UI ให้เพิ่มหรือลบ provider

### Requirement: Custom provider UI ถูกลบออก
ระบบ SHALL ไม่มี UI สำหรับสร้าง, แก้ไข, หรือลบ provider — การแก้ไขที่ยังอนุญาตคือ usagePercent/limit/remaining ผ่าน UsageEditForm เท่านั้น

#### Scenario: ไม่มีปุ่ม add provider
- **WHEN** ผู้ใช้เปิด DashboardPage
- **THEN** ไม่มีปุ่ม "Add Provider" หรือ form สำหรับสร้าง provider ใหม่
