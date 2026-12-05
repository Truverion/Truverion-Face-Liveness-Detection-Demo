"""Shared adapter for the supplied Face Liveness SDK (engine/ files required)."""
from __future__ import annotations
import os
import sys
import threading
import time
from pathlib import Path
from typing import Any
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_LOCK = threading.RLock()
_INITIALIZED = False
_INIT_ERROR = None
_SDK = None

class LivenessError(Exception):
    pass

def sdk_info() -> dict:
    try:
        from engine import header
        def decode(v):
            return v.decode('utf-8', 'replace') if isinstance(v, bytes) else str(v)
        return {'installed': True, 'version': decode(header.get_version()), 'hardware_id': decode(header.get_deviceid())}
    except (ImportError, OSError, AttributeError, RuntimeError) as exc:
        return {'installed': False, 'version': None, 'hardware_id': None, 'error': str(exc)}

def initialize() -> None:
    global _INITIALIZED, _INIT_ERROR, _SDK
    with _LOCK:
        if _INITIALIZED:
            return
        if _INIT_ERROR:
            raise LivenessError(_INIT_ERROR)
        try:
            from engine import header as sdk
            binary_dir = ROOT / 'engine' / 'bin'
            if not binary_dir.is_dir():
                raise LivenessError('SDK model files are missing: engine/bin. Copy the vendor engine into the project root.')
            key = os.environ.get('FL_LICENSE_KEY', '').strip()
            status = -1
            if key:
                status = sdk.init_sdk(str(binary_dir).encode(), key.encode())
            if status != 0 and (ROOT / 'license.txt').is_file():
                status = sdk.init_sdk_offline(str(binary_dir).encode(), str(ROOT / 'license.txt').encode())
            if status != 0:
                raise LivenessError('SDK activation failed. Set FL_LICENSE_KEY or provide a valid license.txt in the project root. SDK code: %s' % status)
            _SDK = sdk
            _INITIALIZED = True
        except (ImportError, OSError, AttributeError) as exc:
            _INIT_ERROR = 'Cannot load the face liveness SDK engine. Copy the vendor engine/ folder and install native dependencies. Detail: %s' % exc
            raise LivenessError(_INIT_ERROR) from exc
        except LivenessError as exc:
            _INIT_ERROR = str(exc)
            raise

def decode_image(content: bytes) -> np.ndarray:
    if not content:
        raise LivenessError('No image data was provided.')
    if len(content) > 15 * 1024 * 1024:
        raise LivenessError('Image exceeds the 15 MB limit.')
    img = cv2.imdecode(np.frombuffer(content, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None or img.size == 0:
        raise LivenessError('Invalid image. Please upload a JPEG or PNG file.')
    if img.shape[0] * img.shape[1] > 25_000_000:
        raise LivenessError('Image resolution is too large (maximum 25 megapixels).')
    return img

def analyze(content: bytes, threshold: float = 0.5) -> dict[str, Any]:
    if not 0 <= float(threshold) <= 1:
        raise LivenessError('Threshold must be between 0.0 and 1.0.')
    mat = decode_image(content)
    initialize()
    with _LOCK:
        started = time.perf_counter()
        result, rect, score, angles = _SDK.check_liveness(mat, float(threshold))
        elapsed_ms = (time.perf_counter() - started) * 1000
    if isinstance(result, bytes):
        result = result.decode('utf-8', 'replace')
    result = str(result)
    data = {'result': result, 'liveness_score': float(score) if score is not None else None,
            'threshold': float(threshold), 'processing_time_ms': round(elapsed_ms, 2),
            'face_rect': None, 'angles': None}
    if rect is not None:
        x1, y1, x2, y2 = (int(v) for v in rect)
        data['face_rect'] = {'x': x1, 'y': y1, 'w': x2 - x1 + 1, 'h': y2 - y1 + 1}
    if angles is not None:
        data['angles'] = {'yaw': float(angles[0]), 'roll': float(angles[1]), 'pitch': float(angles[2])}
    return data
