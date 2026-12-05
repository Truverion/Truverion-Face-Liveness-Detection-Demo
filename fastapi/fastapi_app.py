"""TRUVERION Face Liveness Detection — FastAPI service."""
import base64
import binascii
import os
import sys
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.liveness import LivenessError, analyze, sdk_info

app = FastAPI(title="TRUVERION Face Liveness API", version="1.0.0", description="Single-image face liveness detection using the licensed SDK.")

MAX_UPLOAD_BYTES = 15 * 1024 * 1024

class Base64ImageRequest(BaseModel):
    image: str = Field(description="Base64 encoded JPEG or PNG; data URI also supported")
    threshold: float = Field(default=0.5, ge=0.0, le=1.0)

def process(image: bytes, threshold: float):
    try:
        if not image:
            raise HTTPException(400, "Image data is empty.")
        if len(image) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "Image exceeds the 15 MB limit.")
        return {"status": "ok", "data": analyze(image, threshold)}
    except LivenessError as exc:
        message = str(exc)
        code = 503 if any(s in message.lower() for s in ("sdk", "engine", "license", "activation")) else 400
        raise HTTPException(status_code=code, detail=message) from exc

@app.exception_handler(HTTPException)
async def error_response(request, exc):
    return JSONResponse(status_code=exc.status_code, content={"status": "error", "error": exc.detail})

@app.get("/health")
def health():
    info = sdk_info()
    return {"service": "TRUVERION Face Liveness API", "status": "ready" if info["installed"] else "sdk_missing", "sdk": info}

@app.post("/api/check_liveness")
async def check_liveness(image: UploadFile = File(...), threshold: float = Form(0.5)):
    if not 0.0 <= threshold <= 1.0:
        raise HTTPException(400, "Threshold must be between 0 and 1.")
    payload = await image.read(MAX_UPLOAD_BYTES + 1)
    await image.close()
    return process(payload, threshold)

@app.post("/api/check_liveness_base64")
def check_liveness_base64(body: Base64ImageRequest):
    encoded = body.image.strip()
    if encoded.startswith("data:") and "," in encoded:
        encoded = encoded.split(",", 1)[1]
    try:
        payload = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(400, "Invalid base64 image.") from exc
    return process(payload, body.threshold)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=os.environ.get("HOST", "0.0.0.0"), port=int(os.environ.get("PORT", "8000")))
