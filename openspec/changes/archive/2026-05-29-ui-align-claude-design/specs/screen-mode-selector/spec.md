## ADDED Requirements

### Requirement: Screen mode selector UI
ระบบ SHALL มี UI control ให้ผู้ใช้เลือก screen mode ได้ 3 แบบ: `mascot-hero`, `dashboard-list`, `landscape-stats`

#### Scenario: เลือก mode ได้
- **WHEN** ผู้ใช้คลิก screen mode option
- **THEN** DashboardPage render layout ที่ตรงกับ mode ที่เลือก

#### Scenario: Default mode
- **WHEN** เปิด DashboardPage ครั้งแรก
- **THEN** screen mode เป็น `mascot-hero`

### Requirement: Mascot Hero layout
ใน mode `mascot-hero` ระบบ SHALL แสดง mascot ขนาดใหญ่กลาง screen พร้อม usage % ของ active provider และ mood indicator

#### Scenario: Mascot Hero render
- **WHEN** screenMode = `mascot-hero`
- **THEN** render MascotMood component ขนาด lg พร้อม pct ของ provider ที่ usagePercent สูงสุด

### Requirement: Dashboard List layout
ใน mode `dashboard-list` ระบบ SHALL แสดง provider rows ทั้ง 3 พร้อมแถบสีแบรนด์ด้านซ้ายของแต่ละ row

#### Scenario: Dashboard List render
- **WHEN** screenMode = `dashboard-list`
- **THEN** render ProviderStatusRow ทุก provider ใน stack layout

### Requirement: Landscape Stats layout
ใน mode `landscape-stats` ระบบ SHALL แสดง provider cards แบบ grid หรือ horizontal layout เหมาะสำหรับหน้าจอกว้าง

#### Scenario: Landscape Stats render
- **WHEN** screenMode = `landscape-stats`
- **THEN** render ProviderStatusCard ทุก provider ใน horizontal grid (3 columns)
