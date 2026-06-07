# PixelLimit — สรุป Stack และวิธีใช้งาน

โปรเจ็กต์นี้คือ **monitor การใช้งาน rate limit** ของ AI 3 ตัว (Claude, Codex/GPT, Gemini) แสดงผลบน:
1. **เว็บ dashboard** (React) — ใช้ดู/แก้ค่า usage
2. **จอ ESP32 + TFT 320x240** (CYD ESP32-2432S028R) — แสดงผลแบบ pixel-art พร้อม mascot

ทั้งหมดรันใน LAN/USB ของคุณ ไม่มี cloud

---

## 1. Stack สรุป

| ชั้น | เทคโนโลยี | หน้าที่ |
|------|-----------|---------|
| **Backend** | Python 3 + FastAPI + Uvicorn | API serve usage data, push ไป ESP32 |
| **Source of truth** | `backend/data/providers.json` | ไฟล์เดียวที่เก็บ % / limit / remaining ของแต่ละ provider |
| **Frontend** | React + Vite + MUI + TypeScript | Dashboard แก้ค่า + preview จอ ESP32 |
| **Firmware** | C++ / Arduino + LVGL 8 + TFT_eSPI + XPT2046_Touchscreen | UI บน ESP32 (3 หน้าจอ, mascot animation, touch) |
| **Build firmware** | PlatformIO (`pio`) | compile + flash |
| **ขนส่งข้อมูล** | USB Serial (JSON ต่อบรรทัด) หรือ WiFi HTTP polling | เลือกอย่างใดอย่างหนึ่งใน `esp32/src/config.h` |

---

## 2. โครงสร้างไฟล์

```
PixelLimit/
├── backend/
│   ├── main.py              FastAPI entrypoint
│   ├── poll_loop.py         ★ live tracker — push Claude, Codex, Gemini usage ไป ESP32 ทุก 60s
│   ├── tune.py              ★ calibrate limits ให้ตรง Claude UI
│   ├── pollers/
│   │   ├── claude_poller.py read Claude Code logs → snapshot
│   │   ├── codex_poller.py  read ChatGPT desktop rollout/SQLite/live quota → snapshot
│   │   └── gemini_poller.py read Antigravity desktop cockpit account configuration → snapshot
│   ├── api/
│   │   ├── providers.py     GET/PUT /providers + /status
│   │   └── serial.py        POST /serial/push  → ส่ง JSON ไป COM port
│   ├── data/providers.json  ★ ข้อมูลจริงอยู่ที่นี่
│   ├── models.py            Pydantic models
│   └── serial_output.py     encode JSON เป็นบรรทัดแล้วเขียนลง serial
├── frontend/
│   └── src/components/      DashboardPage, DevicePreview, MascotMood, ...
└── esp32/
    ├── platformio.ini       config build + libraries + pin map
    ├── send_test.py         ★ script ส่ง JSON ทดสอบไป COM3 (ไม่ต้องใช้ backend)
    └── src/
        ├── main.cpp         setup display + touch (HSPI) + loop
        ├── display_ui.cpp   LVGL UI: 3 หน้าจอ, mascot, % bar
        ├── serial_parser.cpp  parse JSON บรรทัดที่เข้ามาจาก USB
        ├── wifi_client.cpp    fetch HTTP /status (WiFi mode)
        └── config.h           เลือก SERIAL หรือ WIFI mode, WiFi creds
```

---

## 3. การทำงานในภาพรวม

```
┌────────────────────┐    PUT/POST     ┌─────────────────┐
│  React Dashboard   │ ─────────────▶  │  FastAPI        │
│  (localhost:5173)  │                  │  (port 8000)    │
└────────────────────┘ ◀─── GET ─────   │                 │
                                        │  providers.json │ ◀── source of truth
                                        └─────────────────┘
                                                 │
                       ┌─────────────────────────┼──────────────────────┐
                       │                                                │
                ┌──────▼──────┐                                  ┌──────▼──────┐
                │ Serial mode │                                  │ WiFi mode   │
                │ POST        │                                  │ ESP32 polls │
                │ /serial/push│                                  │ /status เอง │
                │  → COM3     │                                  │   ทุก 10s   │
                └──────┬──────┘                                  └──────┬──────┘
                       │                                                │
                       │            ┌─────────────────────────┐         │
                       └───────────▶│  ESP32 + จอ TFT 320×240 │◀────────┘
                                    │  LVGL UI + mascot + touch│
                                    └─────────────────────────┘
```

**ESP32 มี 2 โหมดเชื่อมต่อ** — เลือกใน [esp32/src/config.h](esp32/src/config.h):

- `CONNECTION_MODE_SERIAL` (default) → รอรับ JSON ทาง USB ไม่ต้องมี WiFi
- `CONNECTION_MODE_WIFI` → ESP32 ดึง `/status` จาก backend เอง ผ่าน WiFi

---

## 4. วิธีรัน — เลือกแค่ flow ที่ต้องการ

### Flow A: เห็น % บนจอ ESP32 (ไม่ต้องเปิด backend/web — ง่ายสุด)

```powershell
# 1. flash firmware (ทำครั้งเดียว ถ้ายังไม่ได้ flash)
python -m platformio run -e esp32dev -t upload -d "d:\AI workspace\PixelLimit\esp32"

# 2. ส่ง JSON ทดสอบ
python "d:\AI workspace\PixelLimit\esp32\send_test.py" COM3

# หรือ loop ส่งทุก 3 วินาที (% วนเปลี่ยน ดู mood เปลี่ยน)
python "d:\AI workspace\PixelLimit\esp32\send_test.py" COM3 --loop
```

ESP32 จะอ่าน JSON แล้วอัปเดต UI ทันที

### Flow A+: เห็น % Claude **จริง** จาก Claude Code ทุก 60 วินาที ⭐

ใช้ [claude-monitor](https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor)
อ่าน local JSONL logs ของ Claude Code + ใช้ **P90 dynamic limit calculator** ของ
claude-monitor (เรียนรู้ limit จาก past sessions ที่ user เคยชน — ฉลาดกว่าค่า
hardcoded) ส่งทั้ง session %, week %, session reset countdown, week reset date
ไป ESP32

```powershell
# 1. install dependency (ครั้งเดียว)
pip install claude-monitor

# 2. รัน live tracker — auto update providers.json + push ESP32 ทุก 60s
cd "d:\AI workspace\PixelLimit\backend"
$env:PIXELLIMIT_SERIAL_PORT="COM3"
python poll_loop.py --plan team
```

แค่นี้! P90 dynamic limit จะ match กับ `claude-monitor` CLI ตรงๆ ไม่ต้อง calibrate

บรรทัดแรกของ log:
```
PixelLimit tracker plan=team session_limit=p90-dynamic weekly_limit=3300000 ...
claude 75% [messages wins] | tok 128797/272824 (47%) | $112.22/$41.55 (100%) | msg 188/250 (75%) | model=claude-opus-4-7 | reset 15:00 | week 22%
```

log แสดงทั้ง 3 metrics:
- **tok** = token usage (P90 limit จาก past sessions)
- **$** = cost usage (P90 cost limit)
- **msg** = message count usage
- **[X wins]** = metric ไหนถูกใช้แสดงบน ESP32

#### Metric selection — `--metric` flag

Claude UI ใช้สูตร private ที่ผสมระหว่าง cost + messages ตามสัดส่วนที่ขยับได้:
- **ช่วงต้น session** (Opus หนัก, messages น้อย) → cost dominates
- **ช่วงปลาย session** (messages เยอะ) → messages dominates

**Default = `blend`** (เฉลี่ย cost + messages) — match Claude UI ดีที่สุดทุกช่วง:

```powershell
python poll_loop.py --plan team                       # default = blend (avg cost + messages) ⭐
python poll_loop.py --plan team --metric messages     # ดีตอนใช้ไปนานๆ
python poll_loop.py --plan team --metric cost         # ดีตอนเริ่ม session ใหม่
python poll_loop.py --plan team --metric tokens       # ตาม claude-monitor CLI default
python poll_loop.py --plan team --metric max          # safest warning (สูงสุดของ 3)
```

ตัวอย่างจริง: Claude UI 22% → blend 25% ✓ messages อย่างเดียวให้ 5% (ห่าง 17pp), cost อย่างเดียวให้ 36% (ห่าง 14pp)

#### `--pct-offset` — bias เผื่อความคลาด

Claude UI มักนำ script ~2pp เพราะ poll ทุก 60s + Claude server-side formula ต่างจาก local estimate **default = +2** ปิดได้ด้วย `--pct-offset 0`:

```powershell
python poll_loop.py --plan team --pct-offset 2   # default — บวก 2 เผื่อกัน
python poll_loop.py --plan team --pct-offset 0   # ปิด bias ใช้ค่าดิบ
python poll_loop.py --plan team --pct-offset 5   # ถ้าคลาดมากกว่านั้น
```

โค้ดภายในยังนับ metrics ดิบเหมือนเดิม — offset เพิ่มเฉพาะ `usagePercent` ก่อนส่ง ESP32

#### Flags ทั้งหมด

```powershell
python poll_loop.py --plan team                       # default
python poll_loop.py --plan team --no-p90              # ใช้ค่า plan hardcoded แทน P90
python poll_loop.py --plan team --session-limit 150000   # override token limit
python poll_loop.py --plan team --codex-sessions "C:\Users\opasg\.codex\sessions"  # override Codex rate-limit source
python poll_loop.py --plan team --codex-db "C:\Users\opasg\.codex\state_5.sqlite"  # override Codex SQLite fallback source
python poll_loop.py --plan team --gemini-model gemini-3.5-flash-low  # เลือก Gemini model ที่ต้องการ track
python poll_loop.py --plan team --gemini-limit 2000                  # override Gemini limit count
python poll_loop.py --plan team --gemini-cockpit "C:\Users\opasg\.antigravity_cockpit"  # override path cockpit
python poll_loop.py --plan team --cost-limit 50         # override cost limit ($)
python poll_loop.py --plan team --message-limit 200     # override message limit
python poll_loop.py --plan team --interval 30           # อัปเดตทุก 30s
python poll_loop.py --once                              # รันรอบเดียว
```

#### Model name แสดงบน ESP32

ESP32 แสดงชื่อ model จริงที่ใช้อยู่ (ดึงจาก `perModelStats` ของ active block สำหรับ Claude, หรือ model name สำหรับ Codex และ Gemini):
- `claude-opus-4-7` → "CLAUDE OPUS 4.7"
- `claude-sonnet-4-6` → "CLAUDE SONNET 4.6"
- `claude-haiku-4-5` → "CLAUDE HAIKU 4.5"
- `gemini-3.5-flash-low` → "GEMINI 3.5 FLASH (LOW)"

ถ้า session ใช้หลาย models — แสดง model ที่ใช้ tokens เยอะที่สุด

#### `tune.py` — calibrate manual (ใช้น้อยลงเพราะ P90 + multi-metric จัดการได้)

ถ้า % ยังไม่ตรง UI — ใช้ tune.py ดู suggested overrides:

```powershell
python tune.py 76 22            # session 76%, weekly 22% จาก UI → print suggested flags
python tune.py 76 22 --apply    # เขียน defaults ลงไฟล์เลย
```

#### หน้า Stats บน ESP32 (กดปุ่ม **C**) จะแสดง

- **USAGE**: session % (calibrated ตาม `tune.py`)
- **RESET IN**: countdown H:M ถึงเวลา session reset (จาก endTime ของ active block — แม่นยำ)
- **WEEK**: weekly % + reset date (เช่น `20% JUN 02`) — date อาจคลาด 1 วัน (Claude weekly window ไม่ publish)

#### Limitation ที่ยังเหลือ

- Codex อ่าน 5h/7d rate limit จริงจาก Codex desktop rollout logs; Gemini อ่านจาก Antigravity cockpit account configuration อัตโนมัติ
- ถ้าอยาก match Claude UI เป๊ะตลอด → ต้องใช้ API key (อ่าน rate-limit headers จาก server โดยตรง)
- mascot mood เปลี่ยนตาม **% เหลือ**: ≥75 HAPPY, ≥50 CHILL, ≥25 TIRED, ≥10 WORRY, <10 DEAD

### Flow B: ใช้ backend + dashboard เต็มระบบ (Serial mode)

```powershell
# 1. backend
cd "d:\AI workspace\PixelLimit\backend"
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
$env:PIXELLIMIT_SERIAL_PORT="COM3"
uvicorn main:app --reload --port 8000

# 2. (terminal ใหม่) frontend
cd "d:\AI workspace\PixelLimit\frontend"
npm install
npm run dev
# เปิด http://localhost:5173

# 3. แก้ % บน dashboard → กดปุ่ม "Push to ESP32"
#    หรือสั่งเอง:
curl -X POST http://localhost:8000/serial/push
```

### Flow C: WiFi mode (ESP32 ดึงเอง)

แก้ [esp32/src/config.h](esp32/src/config.h):

```cpp
#define CONNECTION_MODE CONNECTION_MODE_WIFI
#define WIFI_SSID "ชื่อ wifi ของคุณ"
#define WIFI_PASSWORD "รหัสผ่าน"
#define API_HOST "192.168.1.xxx"   // IP คอมที่รัน backend
```

แล้ว flash ใหม่ + รัน backend แบบเปิดให้ LAN เข้าถึง:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

ESP32 จะ poll `/status` เอง ทุก 10 วินาที (ตั้งใน `API_POLL_INTERVAL_MS`)

---

## 5. JSON format ที่ ESP32 รับ (Serial mode)

หนึ่งบรรทัดต่อ message ปิดด้วย `\n`:

```json
{"providers":[
  {"id":"claude","pct":64,"rem":43000,"st":"N","srst":1780239600,"wpct":20,"wrst":1780318800},
  {"id":"codex","pct":82,"rem":90,"st":"W"},
  {"id":"gemini","pct":12,"rem":1760,"st":"N"}
],"ts":1780225657}
```

| field | ความหมาย | บังคับ? |
|-------|----------|---------|
| `id` | `claude` / `codex` / `gemini` | ใช่ |
| `pct` | 0-100 (session %) | ใช่ |
| `rem` | tokens/requests ที่เหลือ | ใช่ |
| `st` | `N`=Normal, `W`=Warning, `C`=Critical, `X`=Offline | ใช่ |
| `srst` | session reset (unix sec) — หน้า Stats ใช้คำนวณ countdown | ไม่ |
| `wpct` | weekly % used (0-100) — หน้า Stats แสดงใน WEEK panel | ไม่ |
| `wrst` | weekly reset (unix sec) — แสดงเป็น MMM DD | ไม่ |
| `mdl` | model id (เช่น `claude-opus-4-7`) — ESP32 format เป็น "CLAUDE OPUS 4.7" | ไม่ |
| `ts` | sender's wall-clock time (unix sec) — ESP32 ใช้คำนวณ countdown | ไม่ |

ESP32 จะ override mascot mood ตาม `pct` อัตโนมัติ: ≥75% remain = HAPPY, ≥50% = CHILL, ≥25% = TIRED, ≥10% = WORRY, <10% = DEAD

---

## 6. UI บน ESP32 (3 หน้าจอ)

กดปุ่ม **A / B / C** มุมขวาบนของจอเพื่อสลับ:

| ปุ่ม | หน้าจอ | แสดงอะไร |
|------|--------|----------|
| **A** | Hero | mascot ตัวใหญ่ + % ของ provider ที่เลือก + progress bar |
| **B** | List | 3 แถว provider เรียงกัน + mascot เล็ก |
| **C** | Stats | mascot + USAGE (session %) / RESET IN (countdown H:M) / WEEK (week % + reset date) |

กดปุ่ม **CLD / CDE / GEM** แถบล่างเพื่อเปลี่ยน provider

### Hardware (CYD ESP32-2432S028R)
- จอ ILI9341 320×240 บน VSPI (CS=15, DC=2, SCLK=14, MOSI=13, MISO=12)
- Backlight GPIO 21
- Touch XPT2046 บน **HSPI แยก** (CS=33, IRQ=36, MOSI=32, MISO=39, CLK=25)
- Calibration เก็บใน NVS key `tcalv4`

### Calibrate touch
แตะค้างที่จอภายใน **2 วินาทีแรกหลังบูต** ≥1.5 วินาที → เข้า wizard แตะ crosshair 4 มุม

---

## 7. Troubleshooting ที่เจอบ่อย

| อาการ | สาเหตุ / แก้ |
|-------|--------------|
| `pio` ไม่รู้จัก | ใช้ `python -m platformio` แทน หรือเพิ่ม `C:\Users\<user>\AppData\Roaming\Python\Python314\Scripts` ใน PATH |
| `could not open port COM3` | ปิด `pio device monitor` หรือ Arduino IDE ก่อน (1 port = 1 process) |
| Upload fail | กดปุ่ม BOOT ค้างตอน upload เริ่ม |
| แตะปุ่มไม่ตอบ | มี timer animation ที่ wipe screen ระหว่างกด → แก้แล้ว (mascot อยู่ใน container ของตัวเอง) |
| % เป็น 0 ตลอด | ยังไม่มี data เข้า — ส่ง `send_test.py` หรือเปิด backend แล้ว POST `/serial/push` |
| % header เป็น `78%` ตลอด | hardcode เก่า — แก้แล้วใช้ค่าจริง |
| Touch กดผิดตำแหน่ง | รัน calibration wizard (แตะค้างตอนบูต) |

---

## 8. คำสั่งที่ใช้บ่อย

```powershell
# build + flash + monitor (ในที่เดียว)
cd "d:\AI workspace\PixelLimit\esp32"
python -m platformio run -t upload
python -m platformio device monitor

# ทดสอบ % ทันที (ไม่ต้องเปิด backend)
python send_test.py COM3
python send_test.py COM3 --loop

# ★ live tracker — Claude usage จริง push ทุก 60s
cd ..\backend
$env:PIXELLIMIT_SERIAL_PORT="COM3"
python poll_loop.py --plan team

# ★ calibrate limits ให้ตรง Claude UI (อ่านจาก /usage)
python tune.py 64 20            # suggested flags only
python tune.py 64 20 --apply    # แก้ defaults ในไฟล์เลย

# backend (ถ้าจะใช้ dashboard)
cd ..\backend
$env:PIXELLIMIT_SERIAL_PORT="COM3"
uvicorn main:app --reload

# frontend
cd ..\frontend
npm run dev   # http://localhost:5173
```

---

## 9. ค่าตัวอย่างใน providers.json

```json
{
  "providers": {
    "claude": {"usagePercent": 45, "limit": 1000, "remaining": 550},
    "codex":  {"usagePercent": 82, "limit": 500,  "remaining": 90},
    "gemini": {"usagePercent": 12, "limit": 2000, "remaining": 1760}
  }
}
```

แก้ไฟล์นี้ตรงๆ ก็ได้ แล้ว push: `curl -X POST http://localhost:8000/serial/push`

หรือใช้ dashboard กดปุ่มเพิ่ม/ลดค่า (ใช้ PUT API ใต้ฮูด)


```powershell
# 1. install dependency (ครั้งเดียว)
pip install claude-monitor

# 2. รัน live tracker — auto update providers.json + push ESP32 ทุก 60s
cd "d:\AI workspace\PixelLimit\backend"
$env:PIXELLIMIT_SERIAL_PORT="COM3"
python poll_loop.py --plan team               # Claude Team = 44k tokens/5hr
python poll_loop.py --plan pro                # Pro = 19k tokens/5hr
python poll_loop.py --plan max5 --interval 30 # Max plan, อัปเดตทุก 30s
python poll_loop.py --once                    # รันรอบเดียว แล้วออก (สำหรับ test)
```


 ฝั่ง Backend (FastAPI):

    cd "D:\AI workspace\PixelLimit\backend"
    $env:PIXELLIMIT_SERIAL_PORT="COM3"
    uvicorn main:app --reload --port 8000

  ฝั่ง Frontend (React):

    cd "D:\AI workspace\PixelLimit\frontend"
    npm run dev