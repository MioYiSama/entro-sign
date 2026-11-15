import base64
import hashlib
import hmac
import math
import re
from datetime import datetime

import cv2
import numpy as np
import zxingcpp
from fastapi import HTTPException

from entro_sign.constants import QR_GRACE_S, QR_PERIOD_S
from entro_sign.models import Checkpoint

_TOKEN = re.compile(r"ES1\.([1-9][0-9]*)\.(0|[1-9][0-9]*)\.([A-Za-z0-9_-]{16})")


def _mac(cp: Checkpoint, slot: int) -> str:
    digest = hmac.new(cp.secret, f"{cp.id}.{slot}".encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=")[:16].decode("ascii")


def make_token(cp: Checkpoint, now: datetime) -> tuple[str, int]:
    timestamp = now.timestamp()
    slot = math.floor(timestamp / QR_PERIOD_S)
    refresh_in_ms = math.ceil(((slot + 1) * QR_PERIOD_S - timestamp) * 1000)
    return f"ES1.{cp.id}.{slot}.{_mac(cp, slot)}", refresh_in_ms


def parse_token(text: str) -> tuple[int, int, str] | None:
    match = _TOKEN.fullmatch(text)
    if match is None:
        return None
    try:
        return int(match[1]), int(match[2]), match[3]
    except ValueError:
        return None


def verify_slot(cp: Checkpoint, slot: int, mac: str, now: datetime) -> bool:
    timestamp = now.timestamp()
    return (
        slot <= math.floor(timestamp / QR_PERIOD_S)
        and (slot + 1) * QR_PERIOD_S + QR_GRACE_S >= timestamp
        and slot * QR_PERIOD_S >= cp.opened_at.timestamp() - QR_PERIOD_S
        and len(mac) == 16
        and mac.isascii()
        and hmac.compare_digest(_mac(cp, slot), mac)
    )


def decode_tokens(image_bytes: bytes) -> list[str]:
    try:
        image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    except cv2.error:
        image = None
    if image is None:
        raise HTTPException(status_code=422, detail="图片无法读取")
    return [
        barcode.text
        for barcode in zxingcpp.read_barcodes(image, formats=zxingcpp.BarcodeFormats(zxingcpp.BarcodeFormat.QRCode))
        if barcode.text.startswith("ES1.")
    ]
