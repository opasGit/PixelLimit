"""Quick helper to push a fake status payload to the ESP32 over USB serial.

Usage:
    python send_test.py                       # one-shot, defaults
    python send_test.py COM3                  # specify port
    python send_test.py COM3 --loop           # send every 3s (vary values)
"""
import argparse
import json
import sys
import time

import serial


def payload(claude=45, codex=82, gemini=12):
    def status_code(pct):
        if pct >= 90:
            return "C"
        if pct >= 70:
            return "W"
        return "N"

    return {
        "providers": [
            {"id": "claude", "pct": claude, "rem": max(0, 1000 - claude * 10), "st": status_code(claude)},
            {"id": "codex",  "pct": codex,  "rem": max(0, 500  - codex  * 5),  "st": status_code(codex)},
            {"id": "gemini", "pct": gemini, "rem": max(0, 2000 - gemini * 20), "st": status_code(gemini)},
        ]
    }


def send(port: str, body: dict):
    line = (json.dumps(body, separators=(",", ":")) + "\n").encode("utf-8")
    with serial.Serial(port, 115200, timeout=1) as s:
        time.sleep(2)  # let ESP32 finish boot if just reset
        s.write(line)
        print(f"sent {len(line)} bytes -> {port}: {line.decode().strip()}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("port", nargs="?", default="COM3")
    parser.add_argument("--loop", action="store_true")
    args = parser.parse_args()

    if not args.loop:
        send(args.port, payload())
        return

    i = 0
    while True:
        body = payload(claude=(40 + i) % 100, codex=(75 + i) % 100, gemini=(10 + i) % 100)
        send(args.port, body)
        i += 7
        time.sleep(3)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
