## ADDED Requirements

### Requirement: Pct-based mood thresholds
ระบบ SHALL map usage % → mood ตาม thresholds: ≥75 = happy, ≥50 = chill, ≥25 = tired, ≥10 = worried, <10 = dead

#### Scenario: getMood ส่งค่าถูกต้อง
- **WHEN** เรียก getMood(pct) ด้วย pct ต่างๆ
- **THEN** getMood(92) = 'happy', getMood(62) = 'chill', getMood(38) = 'tired', getMood(18) = 'worried', getMood(5) = 'dead'

### Requirement: 5 mood states พร้อม pixel art frames
ระบบ SHALL มี MASCOT_FRAMES ที่มี 2 frames ต่อ mood (happy, chill, tired, worried, dead) ported จาก `design-reference/pixel.jsx`

#### Scenario: MASCOT_FRAMES ครบ
- **WHEN** import MASCOT_FRAMES จาก `lib/mascot.ts`
- **THEN** มี key: happy, chill, tired, worried, dead — แต่ละ key มี array 2 frames

### Requirement: 2-frame idle animation
ระบบ SHALL animate mascot frame toggle ที่ interval ~600ms (default animSpeed=1)

#### Scenario: Animation toggle
- **WHEN** MascotMood render บน screen
- **THEN** frame index สลับระหว่าง 0 กับ 1 ทุก ~600ms

### Requirement: MascotMood component รับ pct + providerKey
MascotMood SHALL รับ props `pct: number` และ `providerKey: ProviderId` แทน `status: ProviderStatus`

#### Scenario: Mood derive จาก pct
- **WHEN** MascotMood ได้รับ pct=38
- **THEN** render mascot ในสถานะ tired

#### Scenario: MascotMood ใช้สีตาม providerKey ใน Full Color palette
- **WHEN** palette = 'color' และ providerKey = 'claude'
- **THEN** mascot body color เป็น coral (#D97757)
