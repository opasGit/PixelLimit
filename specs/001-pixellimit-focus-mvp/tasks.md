# Tasks: PixelLimit Focus MVP

**Input**: เอกสารออกแบบจาก `specs/001-pixellimit-focus-mvp/`

**Prerequisites**: `plan.md`, `research.md`, `data-model.md`, `contracts/api.md`, `quickstart.md`

**หมายเหตุ**: feature นี้ยังไม่มี `spec.md` ในโฟลเดอร์ feature ดังนั้น task list นี้จัดกลุ่มจาก `plan.md`, `data-model.md`, `contracts/api.md`, `quickstart.md` และลำดับงาน 16 ข้อที่ผู้ใช้กำหนดโดยตรง

**Tests**: รวม task ทดสอบเฉพาะจุดที่จำเป็นสำหรับ backend/frontend และ end-to-end ตาม requirement

**กฎ design-reference**: `design-reference/` เป็น read-only reference ห้ามแก้ไฟล์ต้นฉบับในโฟลเดอร์นี้ เว้นแต่มีเหตุผลชัดเจนและต้องระบุไว้ใน task ใหม่แยกต่างหาก

## Format: `[ID] [P?] [Story] Description`

- **[P]**: ทำขนานได้ เพราะแก้คนละไฟล์และไม่รอ task ที่ยังไม่เสร็จ
- **[Story]**: ระบุ user story เฉพาะ task ใน phase ของ story
- ทุก task ระบุ path ของไฟล์ที่จะสร้างหรือแก้ และระบุ dependency เมื่อมี

## User Stories

- **US1 Backend Source of Truth (P1)**: ผู้ใช้และ client อ่าน/แก้ usage ของ CLAUDE, CODEX, GEMINI จาก backend local ได้
- **US2 Web Dashboard (P2)**: ผู้ใช้ดูและแก้ usage ผ่าน React dashboard พร้อม ESP32 preview และ mascot mood ได้
- **US3 ESP32 Display Client (P3)**: ESP32 แสดงสถานะ 3 provider ได้ทั้ง USB Serial และ Wi-Fi mode
- **US4 Local Run & Integration (P4)**: ระบบรัน local และทดสอบ end-to-end serial/Wi-Fi ได้ตาม README

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: เตรียมโครงสร้าง project ให้พร้อมสำหรับ backend, frontend, ESP32 และเอกสารประกอบ

- [X] T001 สร้างโครงสร้างโฟลเดอร์หลัก `backend/`, `backend/api/`, `backend/data/`, `backend/tests/`, `frontend/`, `esp32/src/`, `docs/` ตาม `specs/001-pixellimit-focus-mvp/plan.md`
- [X] T002 [P] สร้าง backend dependency file ใน `backend/requirements.txt` สำหรับ FastAPI, Uvicorn, Pydantic, pyserial และ pytest
- [X] T003 [P] สร้าง backend gitignore เฉพาะส่วนใน `backend/.gitignore` สำหรับ venv, cache, test output และ local serial config
- [X] T004 [P] สร้าง ESP32 PlatformIO scaffold ใน `esp32/platformio.ini` พร้อม dependency LVGL v8, TFT_eSPI และ ArduinoJson
- [X] T005 [P] สร้างเอกสาร reference policy ใน `docs/design-reference.md` โดยระบุว่า `design-reference/` เป็น read-only reference และ map ไฟล์ reference ไปยัง component ใหม่

**Checkpoint**: โครงสร้าง project พร้อม และมี policy ชัดเจนว่าไม่แก้ไฟล์ใน `design-reference/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: เตรียม model, storage และ contract พื้นฐานที่ทุก story ต้องใช้

**CRITICAL**: ต้องทำ phase นี้เสร็จก่อนเริ่ม US1, US2, US3

- [X] T006 สร้าง Pydantic model สำหรับ `Provider`, `SystemStatus`, `ProviderUpdateRequest`, `SerialMessage` ใน `backend/models.py` (depends on T001)
- [X] T007 สร้างค่าตั้งต้นของ provider 3 ตัว CLAUDE, CODEX, GEMINI ใน `backend/data/providers.json` ตาม schema ใน `specs/001-pixellimit-focus-mvp/data-model.md` (depends on T006)
- [X] T008 สร้าง storage helper สำหรับอ่าน/เขียน JSON source of truth ใน `backend/storage.py` (depends on T006, T007)
- [X] T009 สร้าง status calculation helper สำหรับ `normal`, `warning`, `critical`, `offline` ใน `backend/status_rules.py` (depends on T006)
- [X] T010 [P] สร้าง TypeScript type mirror สำหรับ provider/status/update payload ใน `frontend/src/types/provider.ts` (depends on T006)
- [X] T011 [P] สร้าง ESP32 shared data struct สำหรับ provider/status ใน `esp32/src/provider_data.h` (depends on T006)

**Checkpoint**: Data contract กลางพร้อมใช้ทั้ง backend, frontend และ ESP32

---

## Phase 3: User Story 1 - Backend Source of Truth (Priority: P1) MVP

**Goal**: Backend local เป็น source of truth สำหรับสถานะ CLAUDE, CODEX, GEMINI และ expose API พื้นฐาน

**Independent Test**: รัน backend แล้ว `GET /status` ต้องคืน providers ครบ 3 ตัว และ `PUT /providers/{providerId}` ต้องอัปเดตข้อมูลใน JSON file ได้

### Tests for User Story 1

- [X] T012 [P] [US1] เขียน test สำหรับ status rules ใน `backend/tests/test_status_rules.py` (depends on T009)
- [X] T013 [P] [US1] เขียน API test สำหรับ `GET /health` และ `GET /status` ใน `backend/tests/test_status.py` (depends on T006, T007)
- [X] T014 [P] [US1] เขียน API test สำหรับ `PUT /providers/{providerId}` validation และ 404 ใน `backend/tests/test_providers.py` (depends on T006, T008)

### Implementation for User Story 1

- [X] T015 [US1] สร้าง FastAPI app entry point และ CORS config ใน `backend/main.py` (depends on T002, T006)
- [X] T016 [US1] สร้าง router โครงหลักสำหรับ provider endpoints ใน `backend/api/providers.py` (depends on T008, T009, T015)
- [X] T017 [US1] implement `GET /health` ใน `backend/main.py` ให้คืน status/version ตาม `specs/001-pixellimit-focus-mvp/contracts/api.md` (depends on T015)
- [X] T018 [US1] implement `GET /status` ใน `backend/api/providers.py` ให้คืน providers เรียง `claude`, `codex`, `gemini`, `serverTime`, `connectionMode` (depends on T016)
- [X] T019 [US1] implement `PUT /providers/{providerId}` ใน `backend/api/providers.py` สำหรับ update `usagePercent`, `limit`, `remaining`, `resetTime` และ `updatedAt` (depends on T016)
- [X] T020 [US1] เพิ่ม validation error handling ใน `backend/api/providers.py` สำหรับ unknown provider, percent 0-100 และ `remaining <= limit` (depends on T019)
- [X] T021 [US1] เชื่อม router จาก `backend/api/providers.py` เข้า `backend/main.py` (depends on T016, T017, T018, T019, T020)
- [X] T022 [US1] รันและปรับ test backend ใน `backend/tests/test_status_rules.py`, `backend/tests/test_status.py`, `backend/tests/test_providers.py` ให้ผ่าน (depends on T012, T013, T014, T021)

**Checkpoint**: Backend API ใช้งานเดี่ยวได้และผ่าน test

---

## Phase 4: User Story 1 - USB Serial Output Service (Priority: P1)

**Goal**: Backend ส่ง serial JSON line สำหรับ ESP32 USB wired mode ได้

**Independent Test**: เรียก `POST /serial/push` แล้ว service สร้าง payload serial format ถูกต้อง และส่งผ่าน serial port เมื่อพร้อมใช้งาน

### Tests for Serial Output

- [X] T023 [P] [US1] เขียน unit test สำหรับ serial payload mapping `N`, `W`, `C`, `X` ใน `backend/tests/test_serial_output.py` (depends on T006, T009)
- [X] T024 [P] [US1] เขียน API test สำหรับ `POST /serial/push` success และ serial unavailable ใน `backend/tests/test_serial_api.py` (depends on T015)

### Implementation for Serial Output

- [X] T025 [US1] สร้าง serial output service สำหรับแปลง `SystemStatus` เป็น compact JSON line ใน `backend/serial_output.py` (depends on T018, T023)
- [X] T026 [US1] เพิ่ม pyserial port configuration และ safe unavailable handling ใน `backend/serial_output.py` (depends on T025)
- [X] T027 [US1] implement `POST /serial/push` ใน `backend/api/serial.py` (depends on T025, T026)
- [X] T028 [US1] เชื่อม serial router เข้า `backend/main.py` (depends on T027)
- [X] T029 [US1] รันและปรับ serial tests ใน `backend/tests/test_serial_output.py` และ `backend/tests/test_serial_api.py` ให้ผ่าน (depends on T023, T024, T028)

**Checkpoint**: Backend รองรับ USB serial push โดยไม่กระทบ API หลัก

---

## Phase 5: User Story 2 - React + Vite + MUI Foundation (Priority: P2)

**Goal**: Frontend scaffold พร้อม TypeScript, MUI, API client และ app shell

**Independent Test**: รัน frontend dev server แล้วเปิดหน้า app shell ได้ และ API client เรียก backend base URL ได้

### Implementation for Frontend Foundation

- [X] T030 [US2] สร้าง Vite React TypeScript project metadata ใน `frontend/package.json` พร้อม dependencies React 18, Vite 5, MUI v5, Axios, Vitest และ Testing Library (depends on T001)
- [X] T031 [P] [US2] สร้าง Vite config ใน `frontend/vite.config.ts` (depends on T030)
- [X] T032 [P] [US2] สร้าง TypeScript config ใน `frontend/tsconfig.json` และ `frontend/tsconfig.node.json` (depends on T030)
- [X] T033 [P] [US2] สร้าง HTML entry ใน `frontend/index.html` (depends on T030)
- [X] T034 [US2] สร้าง React entry point และ MUI theme provider ใน `frontend/src/main.tsx` (depends on T030, T031, T032, T033)
- [X] T035 [US2] สร้าง app shell ใน `frontend/src/App.tsx` (depends on T034)
- [X] T036 [US2] สร้าง Axios API client สำหรับ `GET /status` และ `PUT /providers/{providerId}` ใน `frontend/src/services/api.ts` (depends on T010, T035)

**Checkpoint**: Frontend base พร้อมต่อยอด dashboard

---

## Phase 6: User Story 2 - Design Reference Migration (Priority: P2)

**Goal**: ย้าย UI concept จาก `design-reference/` ไปเป็น component ใหม่ใน `frontend/src/` โดยไม่แก้ไฟล์ reference

**Independent Test**: Component ใหม่ render ได้โดยอ้างอิง visual direction จาก `design-reference/` และไม่มี git diff ใน `design-reference/`

### Implementation for UI Components

- [X] T037 [P] [US2] สร้าง pixel progress component จากแนวคิด `design-reference/pixel.jsx` ใน `frontend/src/components/PixelProgressBar.tsx` โดยไม่แก้ `design-reference/pixel.jsx` (depends on T034)
- [X] T038 [P] [US2] สร้าง provider row component ใน `frontend/src/components/ProviderStatusRow.tsx` โดยใช้ `frontend/src/components/PixelProgressBar.tsx` (depends on T037)
- [X] T039 [P] [US2] สร้าง provider status card component ใน `frontend/src/components/ProviderStatusCard.tsx` (depends on T010, T037)
- [X] T040 [P] [US2] สร้าง connection mode badge ใน `frontend/src/components/ConnectionModeBadge.tsx` (depends on T010)
- [X] T041 [US2] สร้าง usage edit form จากแนวคิด `design-reference/tweaks-panel.jsx` ใน `frontend/src/components/UsageEditForm.tsx` โดยไม่แก้ `design-reference/tweaks-panel.jsx` (depends on T036)
- [X] T042 [US2] สร้าง dashboard page จากแนวคิด `design-reference/design-canvas.jsx` ใน `frontend/src/components/DashboardPage.tsx` โดยไม่แก้ `design-reference/design-canvas.jsx` (depends on T038, T039, T040, T041)
- [X] T043 [US2] เชื่อม `frontend/src/components/DashboardPage.tsx` เข้า `frontend/src/App.tsx` (depends on T042)

**Checkpoint**: Dashboard component หลักแสดงข้อมูล provider ได้จาก mock/API state

---

## Phase 7: User Story 2 - Dashboard, ESP32 Preview, MascotMood (Priority: P2)

**Goal**: ผู้ใช้เห็น CLAUDE, CODEX, GEMINI, preview หน้าจอ ESP32 และ mood ตามสถานะ usage

**Independent Test**: เปิด dashboard แล้วเห็น provider 3 ตัว, แก้ usage ได้, preview และ mascot เปลี่ยนตาม status

### Tests for Dashboard

- [X] T044 [P] [US2] เขียน component test สำหรับ `PixelProgressBar` status colors ใน `frontend/src/components/PixelProgressBar.test.tsx` (depends on T037)
- [X] T045 [P] [US2] เขียน component test สำหรับ `UsageEditForm` validation และ submit payload ใน `frontend/src/components/UsageEditForm.test.tsx` (depends on T041)
- [X] T046 [P] [US2] เขียน page test สำหรับ dashboard แสดง providers 3 ตัวใน `frontend/src/components/DashboardPage.test.tsx` (depends on T042)

### Implementation for Dashboard Experience

- [X] T047 [US2] สร้าง ESP32 display preview จากแนวคิด `design-reference/device.jsx` ใน `frontend/src/components/DevicePreview.tsx` โดยไม่แก้ `design-reference/device.jsx` (depends on T010, T037)
- [X] T048 [US2] สร้าง MascotMood component และ mapping `normal`, `warning`, `critical`, `offline` ใน `frontend/src/components/MascotMood.tsx` (depends on T010)
- [X] T049 [US2] เพิ่ม ESP32 preview เข้า `frontend/src/components/DashboardPage.tsx` (depends on T047)
- [X] T050 [US2] เพิ่ม MascotMood เข้า `frontend/src/components/DashboardPage.tsx` และเลือก mood จาก worst provider status (depends on T048, T049)
- [X] T051 [US2] เชื่อม save flow ของ `UsageEditForm` กับ `frontend/src/services/api.ts` และ refresh dashboard หลัง update ใน `frontend/src/components/DashboardPage.tsx` (depends on T036, T041, T050)
- [X] T052 [US2] ปรับ responsive layout และ MUI theme สำหรับ desktop/mobile ใน `frontend/src/main.tsx` และ `frontend/src/components/DashboardPage.tsx` (depends on T051)
- [X] T053 [US2] รันและปรับ frontend tests ใน `frontend/src/components/*.test.tsx` ให้ผ่าน (depends on T044, T045, T046, T052)

**Checkpoint**: Web dashboard พร้อมใช้งานสำหรับ MVP

---

## Phase 8: User Story 3 - ESP32 Firmware USB Serial Mode (Priority: P3)

**Goal**: ESP32 อ่าน JSON line จาก USB Serial และ update display state แบบ non-blocking

**Independent Test**: ส่ง serial JSON line ด้วย format ใน `contracts/api.md` แล้ว ESP32 parse เป็น provider 3 ตัวได้

### Implementation for USB Serial Mode

- [X] T054 [US3] สร้าง ESP32 config สำหรับเลือก `CONNECTION_MODE_SERIAL` หรือ `CONNECTION_MODE_WIFI` ใน `esp32/src/config.h` (depends on T004, T011)
- [X] T055 [US3] สร้าง serial parser header สำหรับ JSON line input ใน `esp32/src/serial_parser.h` (depends on T011, T054)
- [X] T056 [US3] implement non-blocking serial read และ ArduinoJson parse ใน `esp32/src/serial_parser.cpp` (depends on T055)
- [X] T057 [US3] เพิ่ม serial mode setup/loop hook ใน `esp32/src/main.cpp` (depends on T056)

**Checkpoint**: ESP32 firmware รับข้อมูลจาก USB serial ได้

---

## Phase 9: User Story 3 - ESP32 Firmware Wi-Fi Mode (Priority: P3)

**Goal**: ESP32 ต่อ Wi-Fi และดึง `GET /status` จาก backend ทุก 10 วินาทีได้

**Independent Test**: ตั้งค่า Wi-Fi/API host แล้ว ESP32 fetch `/status` และ map response เป็น provider data ได้

### Implementation for Wi-Fi Mode

- [X] T058 [US3] สร้าง Wi-Fi client header ใน `esp32/src/wifi_client.h` สำหรับ connect/fetch/parse response (depends on T054)
- [X] T059 [US3] implement Wi-Fi connect และ HTTP GET `/status` ใน `esp32/src/wifi_client.cpp` (depends on T058, T018)
- [X] T060 [US3] implement JSON response mapping จาก backend `SystemStatus` เป็น ESP32 provider data ใน `esp32/src/wifi_client.cpp` (depends on T059)
- [X] T061 [US3] เพิ่ม Wi-Fi mode setup/loop hook ใน `esp32/src/main.cpp` (depends on T060)

**Checkpoint**: ESP32 firmware รับข้อมูลผ่าน Wi-Fi ได้

---

## Phase 10: User Story 3 - LVGL UI for 3 Providers (Priority: P3)

**Goal**: ESP32 แสดง provider 3 ตัวพร้อม progress/status/mood fallback บน TFT ด้วย LVGL

**Independent Test**: เรียก `display_ui::update()` ด้วย provider 3 ตัว แล้วหน้าจอแสดง CLAUDE, CODEX, GEMINI พร้อม bar/status ถูกต้อง

### Implementation for LVGL UI

- [X] T062 [US3] สร้าง LVGL display UI header ใน `esp32/src/display_ui.h` สำหรับ `init()` และ `update()` (depends on T011)
- [X] T063 [US3] implement LVGL base screen, title และ provider rows 3 แถวใน `esp32/src/display_ui.cpp` (depends on T062)
- [X] T064 [US3] implement status color mapping และ compact mascot fallback `[OK]`, `[!]`, `[!!]`, `[--]` ใน `esp32/src/display_ui.cpp` (depends on T063)
- [X] T065 [US3] เชื่อม TFT_eSPI + LVGL init และ `lv_timer_handler()` ใน `esp32/src/main.cpp` (depends on T063)
- [X] T066 [US3] เชื่อม data update จาก serial/Wi-Fi ไปยัง `display_ui::update()` ใน `esp32/src/main.cpp` (depends on T057, T061, T064, T065)
- [X] T067 [US3] ปรับ memory-friendly LVGL buffer สำหรับจอ ILI9341 ใน `esp32/src/main.cpp` และ `esp32/platformio.ini` (depends on T065)

**Checkpoint**: ESP32 display client พร้อมใช้งานทั้งสอง mode

---

## Phase 11: User Story 4 - End-to-End Validation (Priority: P4)

**Goal**: ทดสอบ flow local ตั้งแต่ backend/frontend ไปถึง ESP32 serial และ Wi-Fi

**Independent Test**: ทำตามเอกสาร test แล้วยืนยันได้ว่า update usage จาก dashboard ส่งผลต่อ `/status`, serial payload และ ESP32 display

### End-to-End Tasks

- [X] T068 [US4] สร้าง manual E2E checklist สำหรับ backend + frontend flow ใน `docs/e2e-web-dashboard.md` (depends on T022, T053)
- [X] T069 [US4] สร้าง manual E2E checklist สำหรับ USB Serial mode ใน `docs/e2e-serial-mode.md` (depends on T029, T057, T066)
- [X] T070 [US4] สร้าง manual E2E checklist สำหรับ Wi-Fi mode ใน `docs/e2e-wifi-mode.md` (depends on T022, T061, T066)
- [X] T071 [US4] เพิ่ม sample serial payload สำหรับทดสอบ ESP32 ใน `docs/sample-serial-payloads.md` (depends on T025, T056)
- [X] T072 [US4] รันทดสอบ backend pytest และบันทึกคำสั่งที่ใช้ใน `docs/e2e-web-dashboard.md` (depends on T022, T029)
- [X] T073 [US4] รันทดสอบ frontend Vitest/build และบันทึกคำสั่งที่ใช้ใน `docs/e2e-web-dashboard.md` (depends on T053)
- [X] T074 [US4] รันทดสอบ PlatformIO build และบันทึกคำสั่งที่ใช้ใน `docs/e2e-serial-mode.md` และ `docs/e2e-wifi-mode.md` (depends on T067)

**Checkpoint**: มีหลักฐานการ validate end-to-end ทั้ง serial และ Wi-Fi

---

## Phase 12: Polish & Documentation

**Purpose**: เก็บงานเอกสารและ polish ที่กระทบหลาย story

- [X] T075 [P] เขียน README วิธี run local สำหรับ backend, frontend, ESP32 Wi-Fi, ESP32 USB Serial ใน `README.md` (depends on T068, T069, T070)
- [X] T076 [P] อัปเดต quickstart ให้สอดคล้องกับ README และ path จริงใน `specs/001-pixellimit-focus-mvp/quickstart.md` (depends on T075)
- [X] T077 ตรวจว่าไม่มีไฟล์ใน `design-reference/` ถูกแก้ และบันทึกผลตรวจใน `docs/design-reference.md` (depends on T037, T041, T042, T047)
- [X] T078 รัน full local validation ตาม README และปรับเอกสารสุดท้ายใน `README.md`, `docs/e2e-web-dashboard.md`, `docs/e2e-serial-mode.md`, `docs/e2e-wifi-mode.md` (depends on T072, T073, T074, T075)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 Setup**: เริ่มได้ทันที
- **Phase 2 Foundational**: depends on Phase 1 และ block ทุก user story
- **Phase 3 Backend API**: depends on Phase 2
- **Phase 4 Serial Output Service**: depends on backend API ใน Phase 3
- **Phase 5 Frontend Foundation**: depends on Phase 1 และ TypeScript type จาก Phase 2
- **Phase 6 Design Migration**: depends on Frontend Foundation และห้ามแก้ `design-reference/`
- **Phase 7 Dashboard/Preview/Mascot**: depends on Phase 6
- **Phase 8 ESP32 Serial Mode**: depends on ESP32 scaffold และ shared data struct
- **Phase 9 ESP32 Wi-Fi Mode**: depends on ESP32 config และ backend `GET /status`
- **Phase 10 LVGL UI**: depends on ESP32 serial/Wi-Fi data flow
- **Phase 11 End-to-End Validation**: depends on backend, frontend และ ESP32 feature ที่เกี่ยวข้อง
- **Phase 12 Polish & Documentation**: depends on validation artifacts

### User Story Dependencies

- **US1 Backend Source of Truth (P1)**: เริ่มหลัง Phase 2; เป็น MVP หลัก
- **US2 Web Dashboard (P2)**: เริ่มหลัง Phase 2 และทำขนานกับ US1 บางส่วนได้ แต่ save flow ต้องรอ backend API
- **US3 ESP32 Display Client (P3)**: เริ่มหลัง Phase 2 และ PlatformIO scaffold; Wi-Fi mode ต้องรอ `GET /status`
- **US4 Local Run & Integration (P4)**: เริ่มหลัง US1, US2, US3 ที่เกี่ยวข้องเสร็จ

### Key Task Dependencies

- T006 ต้องมาก่อน T007-T011
- T018 ต้องมาก่อน T059 เพราะ Wi-Fi client ต้องอิง `/status`
- T025-T028 ต้องมาก่อน serial E2E T069
- T036 ต้องมาก่อน T041 และ T051
- T037 ต้องมาก่อน UI tasks ที่ใช้ progress bar
- T057 และ T061 ต้องมาก่อน T066
- T066 ต้องมาก่อน E2E serial/Wi-Fi checklist
- T068-T070 ต้องมาก่อน README finalization T075

---

## Parallel Opportunities

- T002, T003, T004, T005 ทำขนานได้หลัง T001
- T010 และ T011 ทำขนานกับ backend storage helper ได้หลัง T006
- T012, T013, T014 ทำขนานได้หลัง foundational model พร้อม
- T030-T033 ทำขนานได้ใน frontend scaffold
- T037-T040 ทำขนานได้เพราะแยก component คนละไฟล์
- T044-T046 ทำขนานได้เพราะ test คนละ component/page
- T068-T071 ทำขนานได้หลัง feature ที่เกี่ยวข้องเสร็จ
- T075 และ T076 ทำขนานได้หลัง validation checklist พร้อม แต่ต้อง reconcile กันก่อน T078

---

## Parallel Example: Backend MVP

```bash
Task: "T012 [US1] เขียน test สำหรับ status rules ใน backend/tests/test_status_rules.py"
Task: "T013 [US1] เขียน API test สำหรับ GET /health และ GET /status ใน backend/tests/test_status.py"
Task: "T014 [US1] เขียน API test สำหรับ PUT /providers/{providerId} ใน backend/tests/test_providers.py"
```

---

## Parallel Example: Frontend Components

```bash
Task: "T037 [US2] สร้าง PixelProgressBar ใน frontend/src/components/PixelProgressBar.tsx"
Task: "T039 [US2] สร้าง ProviderStatusCard ใน frontend/src/components/ProviderStatusCard.tsx"
Task: "T040 [US2] สร้าง ConnectionModeBadge ใน frontend/src/components/ConnectionModeBadge.tsx"
```

---

## Implementation Strategy

### MVP First

1. ทำ Phase 1 และ Phase 2 ให้เสร็จ
2. ทำ US1 Phase 3 เพื่อให้ backend `GET /status` และ update API ใช้งานได้
3. หยุด validate backend ด้วย pytest และ curl
4. จากนั้นต่อ Phase 4 serial output หรือ Phase 5-7 dashboard ตามลำดับความจำเป็นของ demo

### Incremental Delivery

1. Backend source of truth พร้อม API
2. Serial output พร้อม USB wired mode
3. Frontend dashboard พร้อมแก้ usage
4. ESP32 serial mode
5. ESP32 Wi-Fi mode
6. LVGL UI และ end-to-end validation
7. README วิธีรัน local

### Commit-Sized Rule

- แต่ละ task ควรทำเป็น commit เดี่ยวได้
- ถ้า task ใดเริ่มแตะหลายไฟล์เกินที่ระบุ ให้แตก task ใหม่ก่อน implement
- ห้ามรวมการแก้ backend, frontend และ ESP32 ไว้ใน commit เดียว ยกเว้นเป็น task integration ที่ระบุ dependency ชัดเจน

---

## Extension Hooks

**Optional Pre-Hook**: git  
Command: `/speckit-git-commit`  
Description: Auto-commit before task generation

Prompt: Commit outstanding changes before task generation?  
To execute: `/speckit-git-commit`

**Optional Hook**: git  
Command: `/speckit-git-commit`  
Description: Auto-commit after task generation

Prompt: Commit task changes?  
To execute: `/speckit-git-commit`
