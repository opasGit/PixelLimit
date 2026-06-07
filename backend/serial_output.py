import json
import os
from typing import Final

import serial

from models import SerialMessage, SerialProvider, SystemStatus


SERIAL_PORT_ENV: Final = "PIXELLIMIT_SERIAL_PORT"
SERIAL_BAUD_ENV: Final = "PIXELLIMIT_SERIAL_BAUD"
DEFAULT_BAUD_RATE: Final = 115200

STATUS_SHORT_CODES: Final = {
    "normal": "N",
    "warning": "W",
    "critical": "C",
    "offline": "X",
}


def build_serial_message(status: SystemStatus) -> SerialMessage:
    return SerialMessage(
        providers=[
            SerialProvider(
                id=provider.id,
                pct=provider.usagePercent,
                rem=provider.remaining,
                st=STATUS_SHORT_CODES[provider.status],
            )
            for provider in status.providers
        ],
        ts=int(status.serverTime.timestamp()),
    )


def encode_serial_line(status: SystemStatus) -> str:
    message = build_serial_message(status)
    return json.dumps(message.model_dump(mode="json", exclude_none=True), separators=(",", ":")) + "\n"


def push_status_to_serial(status: SystemStatus) -> int:
    port = os.getenv(SERIAL_PORT_ENV)
    if not port:
        raise RuntimeError("Serial port not available")

    baud_rate = int(os.getenv(SERIAL_BAUD_ENV, str(DEFAULT_BAUD_RATE)))
    line = encode_serial_line(status)
    payload = line.encode("utf-8")

    try:
        with serial.Serial(port=port, baudrate=baud_rate, timeout=1) as serial_port:
            return serial_port.write(payload)
    except serial.SerialException as error:
        raise RuntimeError("Serial port not available") from error
