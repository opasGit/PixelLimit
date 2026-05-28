# Sample Serial Payloads

Every payload is one compact JSON object followed by `\n`.

## Normal

```json
{"providers":[{"id":"claude","pct":45,"rem":550,"st":"N"},{"id":"codex","pct":12,"rem":440,"st":"N"},{"id":"gemini","pct":35,"rem":1300,"st":"N"}],"ts":1779973200}
```

Expected ESP32 state:

- CLAUDE, CODEX, GEMINI rows render green
- Mascot fallback shows `[OK]`

## Warning

```json
{"providers":[{"id":"claude","pct":45,"rem":550,"st":"N"},{"id":"codex","pct":82,"rem":90,"st":"W"},{"id":"gemini","pct":12,"rem":1760,"st":"N"}],"ts":1779973200}
```

Expected ESP32 state:

- CODEX row renders yellow
- Mascot fallback shows `[!]`

## Critical

```json
{"providers":[{"id":"claude","pct":90,"rem":100,"st":"W"},{"id":"codex","pct":82,"rem":90,"st":"W"},{"id":"gemini","pct":97,"rem":60,"st":"C"}],"ts":1779973200}
```

Expected ESP32 state:

- GEMINI row renders red
- Mascot fallback shows `[!!]`

## Offline

```json
{"providers":[{"id":"claude","pct":0,"rem":0,"st":"X"},{"id":"codex","pct":82,"rem":90,"st":"W"},{"id":"gemini","pct":12,"rem":1760,"st":"N"}],"ts":1779973200}
```

Expected ESP32 state:

- CLAUDE row renders gray
- Overall mascot uses the worst active status, so warning/critical still wins over offline when present

## Sending Payloads Manually

Paste one full line into a serial monitor configured at `115200` baud, or send it from a small script that writes the JSON line and newline to the ESP32 serial port.

The backend-generated form is produced by `backend/serial_output.py` and should match this field set:

- `id`: `claude`, `codex`, or `gemini`
- `pct`: usage percent from 0 to 100
- `rem`: remaining quota units
- `st`: `N`, `W`, `C`, or `X`
- `ts`: Unix timestamp in seconds
