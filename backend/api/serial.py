from fastapi import APIRouter, HTTPException

import storage
from serial_output import push_status_to_serial
from status_rules import build_system_status


router = APIRouter()


@router.post("/serial/push")
def push_serial():
    store = storage.load_provider_store()
    status = build_system_status(store, connection_mode="serial")

    try:
        bytes_written = push_status_to_serial(status)
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return {"pushed": True, "bytes": bytes_written}
