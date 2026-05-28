from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.providers import router as providers_router
from api.serial import router as serial_router


app = FastAPI(title="PixelLimit Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(providers_router)
app.include_router(serial_router)


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}
