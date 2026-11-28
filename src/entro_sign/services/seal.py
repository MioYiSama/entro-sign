"""The check-in code and the test it has to pass.

A plain QR code survives a video call, so a classmate can stream it out of the room.
Here the QR only names the checkpoint and time slot; around it sits a field of keyed
noise that changes 30 times a second. One uploaded frame has to reproduce that field
well enough to prove, by the rate-distortion bound, that it carries `seal_min_kbits`
of it. A camera frame does. A video stream spends bitrate / fps on each frame, and
noise that never repeats gives its encoder nothing to predict, so a stream below
`seal_min_kbits * fps` cannot pass whatever its codec.

`render` is the reference encoder; `src/lib/seal.ts` paints the same frames on the
teacher's screen. docs/SEAL.md has the reasoning and the measurements.
"""

import hashlib
import hmac
import itertools
import math
import re
from datetime import datetime
from functools import lru_cache

import cv2
import numpy as np
import zxingcpp
from fastapi import HTTPException

from entro_sign.constants import QR_GRACE_S, QR_PERIOD_S
from entro_sign.models import Checkpoint

GRID = 224  # cells per side
RING = 4  # static sync ring, drawn in 2x2-cell blocks
MODULE = 2  # cells per QR module
QR_MODULES = 25  # the header is always a version 2 QR
WINDOW = 66  # cells kept for the QR and its 4-module quiet zone
FRAME_HZ = 30
FRAMES = QR_PERIOD_S * FRAME_HZ  # fields per slot, none repeated

_TOKEN = re.compile(r"ES2\.([1-9][0-9]*)\.(0|[1-9][0-9]*)")
_QR = zxingcpp.BarcodeFormats(zxingcpp.BarcodeFormat.QRCode)

_PX = 4  # rectified pixels per cell
_MARGIN = 2  # cells of page kept around the symbol while registering
_TILE = 28  # cells per side of an equalizer tile
_TAPS = 6  # equalizer window, in half cells
_SPAN = 3  # consecutive fields one exposure can mix
# A uniform source needs at least log2(sigma^2 / D) / 2 - _SHAPING bits per sample to reach MSE D.
_SHAPING = 0.5 * math.log2(math.pi * math.e / 6)


def slot_seed(cp: Checkpoint, slot: int) -> bytes:
    return hmac.new(cp.secret, f"{cp.id}.{slot}".encode(), hashlib.sha256).digest()


def make_seal(cp: Checkpoint, now: datetime) -> tuple[str, bytes, int]:
    timestamp = now.timestamp()
    slot = math.floor(timestamp / QR_PERIOD_S)
    refresh_in_ms = math.ceil(((slot + 1) * QR_PERIOD_S - timestamp) * 1000)
    return f"ES2.{cp.id}.{slot}", slot_seed(cp, slot), refresh_in_ms


def parse_token(text: str) -> tuple[int, int] | None:
    match = _TOKEN.fullmatch(text)
    if match is None:
        return None
    try:
        return int(match[1]), int(match[2])
    except ValueError:
        return None


def slot_open(cp: Checkpoint, slot: int, now: datetime) -> bool:
    timestamp = now.timestamp()
    return (
        slot <= math.floor(timestamp / QR_PERIOD_S)
        and (slot + 1) * QR_PERIOD_S + QR_GRACE_S >= timestamp
        and slot * QR_PERIOD_S >= cp.opened_at.timestamp() - QR_PERIOD_S
    )


@lru_cache
def _layout() -> tuple[np.ndarray, np.ndarray]:
    """Mask of the field cells, and the frame with only the sync ring drawn."""
    ring = np.ones((GRID, GRID), bool)
    ring[RING:-RING, RING:-RING] = False
    field = ~ring
    start = (GRID - WINDOW) // 2
    field[start:start + WINDOW, start:start + WINDOW] = False
    blocks = ring[::2, ::2]
    count = int(blocks.sum())
    bits = np.unpackbits(np.frombuffer(hashlib.shake_256(b"EntroSign/ring").digest((count + 7) // 8), np.uint8))[:count]
    small = np.full(blocks.shape, 255, np.uint8)
    small[blocks] = np.where(bits == 1, 0, 255)
    return field, np.kron(small, np.ones((2, 2), np.uint8))


def _field(seed: bytes, frame: int, count: int) -> np.ndarray:
    return np.frombuffer(hashlib.shake_256(seed + frame.to_bytes(2, "big")).digest(count), np.uint8)


def render(token: str, seed: bytes, frame: int) -> np.ndarray:
    """Frame `frame` of a slot, one grey byte per cell."""
    field, static = _layout()
    out = static.copy()
    out[field] = _field(seed, frame, int(field.sum()))
    code = zxingcpp.create_barcode(token, zxingcpp.BarcodeFormat.QRCode, ec_level="M", version=2)
    modules = np.asarray(code.to_image(scale=MODULE, add_quiet_zones=False))
    start = (GRID - modules.shape[0]) // 2
    out[start:start + modules.shape[0], start:start + modules.shape[0]] = modules
    return out


@lru_cache(maxsize=8)
def _slot_fields(seed: bytes) -> np.ndarray:
    count = int(_layout()[0].sum())
    return np.stack([_field(seed, frame, count) for frame in range(FRAMES)])


def find_seals(image_bytes: bytes) -> tuple[np.ndarray, list[tuple[str, np.ndarray]]]:
    """The photo in greyscale, and each header in it with the corners of its QR."""
    try:
        gray = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    except cv2.error:
        gray = None
    if gray is None:
        raise HTTPException(status_code=422, detail="图片无法读取")
    found = []
    for code in zxingcpp.read_barcodes(gray, formats=_QR):
        if code.text.startswith("ES2."):
            p = code.position
            found.append((code.text, np.array([[c.x, c.y] for c in (p.top_left, p.top_right, p.bottom_right, p.bottom_left)], np.float32)))
    return gray, found


def symbol_px(quad: np.ndarray) -> float:
    """Width of the whole symbol in photo pixels, the size docs/SEAL.md tabulates kbit against."""
    edges = np.linalg.norm(quad - np.roll(quad, -1, axis=0), axis=1)
    return float(edges.mean()) * GRID / (QR_MODULES * MODULE)


def _rectify(gray: np.ndarray, to_image: np.ndarray) -> np.ndarray:
    """Resample the symbol and its margin onto a grid of `_PX` pixels per cell."""
    size = (GRID + 2 * _MARGIN) * _PX
    to_cells = np.array([[1 / _PX, 0, -_MARGIN], [0, 1 / _PX, -_MARGIN], [0, 0, 1]])
    return cv2.warpPerspective(gray, to_image @ to_cells, (size, size), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


@lru_cache
def _ring_patches() -> list[tuple[int, int, np.ndarray]]:
    """Stretches of the sync ring with the white page beyond them, and where each sits in a rectified image."""
    canvas = cv2.copyMakeBorder(_layout()[1], _MARGIN, _MARGIN, _MARGIN, _MARGIN, cv2.BORDER_CONSTANT, value=255)
    canvas = cv2.resize(canvas, None, fx=_PX, fy=_PX, interpolation=cv2.INTER_NEAREST).astype(np.float32)
    size = canvas.shape[0]
    depth = (RING + _MARGIN) * _PX
    edges = np.linspace(0, size, 9).round().astype(int)
    patches = []
    for a, b in itertools.pairwise(edges):
        for y, x, h, w in ((0, a, depth, b - a), (size - depth, a, depth, b - a), (a, 0, b - a, depth), (a, size - depth, b - a, depth)):
            patches.append((int(y), int(x), canvas[y:y + h, x:x + w]))
    return patches


def _peak(response: np.ndarray) -> tuple[float, float, float]:
    """Sub-pixel location and height of the correlation peak."""
    _, score, _, (x, y) = cv2.minMaxLoc(response)
    dx, dy = float(x), float(y)
    if 0 < x < response.shape[1] - 1:
        left, mid, right = response[y, x - 1], response[y, x], response[y, x + 1]
        dx += 0.5 * (left - right) / (left - 2 * mid + right - 1e-9)
    if 0 < y < response.shape[0] - 1:
        up, mid, down = response[y - 1, x], response[y, x], response[y + 1, x]
        dy += 0.5 * (up - down) / (up - 2 * mid + down - 1e-9)
    return dx, dy, score


def _register(gray: np.ndarray, to_image: np.ndarray, radius: int) -> np.ndarray:
    """Refit the cell-to-image homography on the sync ring, searching `radius` rectified pixels around each patch."""
    rect = _rectify(gray, to_image)
    size = rect.shape[0]
    cells, seen = [], []
    for y, x, patch in _ring_patches():
        h, w = patch.shape
        y0, x0 = max(y - radius, 0), max(x - radius, 0)
        dx, dy, score = _peak(cv2.matchTemplate(rect[y0:min(y + h + radius, size), x0:min(x + w + radius, size)], patch, cv2.TM_CCOEFF_NORMED))
        if score > 0.3:
            cells.append(((x + w / 2) / _PX - _MARGIN, (y + h / 2) / _PX - _MARGIN))
            seen.append(((x0 + dx + w / 2) / _PX - _MARGIN, (y0 + dy + h / 2) / _PX - _MARGIN))
    if len(cells) < 8:
        return to_image
    refit, _ = cv2.findHomography(np.array(cells), cv2.perspectiveTransform(np.array(seen)[None], to_image)[0], cv2.RANSAC, 1.0)
    return to_image if refit is None else refit


def measure(gray: np.ndarray, quad: np.ndarray, seed: bytes) -> float:
    """Kilobits of the slot's field that the photo provably carries.

    Each tile of the photo is equalized by least squares towards the fields the exposure
    may have mixed. Reconstructing a uniform source to mean squared error D takes at least
    log2(sigma^2 / D) / 2 - _SHAPING bits per cell, whatever produced the photo.
    """
    gray = gray.astype(np.float32)
    qr_cells = QR_MODULES * MODULE
    native = (np.linalg.norm(quad[0] - quad[1]) + np.linalg.norm(quad[1] - quad[2])) / 2 / qr_cells
    if native > _PX:
        gray = cv2.resize(gray, None, fx=_PX / native, fy=_PX / native, interpolation=cv2.INTER_AREA)
        quad = quad * (_PX / native)
    a = (GRID - qr_cells) / 2
    b = a + qr_cells
    to_image = cv2.getPerspectiveTransform(np.array([[a, a], [b, a], [b, b], [a, b]], np.float32), quad).astype(np.float64)
    # The QR only spans the middle of the symbol; the ring pins down the rest.
    for radius in (4 * _PX, 2 * _PX, _PX):
        to_image = _register(gray, to_image, radius)
    edge = _MARGIN * _PX
    half = cv2.resize(_rectify(gray, to_image)[edge:-edge, edge:-edge], (2 * GRID, 2 * GRID), interpolation=cv2.INTER_AREA)
    pad = (_TAPS - 2) // 2
    half = cv2.copyMakeBorder(half, pad, pad, pad, pad, cv2.BORDER_REFLECT)
    taps = np.stack([half[dy:dy + 2 * GRID:2, dx:dx + 2 * GRID:2] for dy in range(_TAPS) for dx in range(_TAPS)], axis=-1)
    inner = [y * _TAPS + x for y in (pad, pad + 1) for x in (pad, pad + 1)]

    field = _layout()[0]
    fields = _slot_fields(seed)
    index = np.full(field.shape, -1)
    index[field] = np.arange(int(field.sum()))
    tiles = []
    for y in range(0, GRID, _TILE):
        for x in range(0, GRID, _TILE):
            window = (slice(y, y + _TILE), slice(x, x + _TILE))
            mask = field[window]
            if mask.sum() < 4 * _TAPS * _TAPS:
                continue
            samples = taps[window][mask].astype(np.float64)
            samples = (samples - samples.mean()) / (samples.std() + 1e-9)
            centre = samples[:, inner].mean(axis=1)
            tiles.append((index[window][mask], samples, (centre - centre.mean()) / (centre.std() + 1e-9)))

    # A rolling shutter can catch a few consecutive fields in one frame. Find which.
    power = np.zeros(FRAMES)
    for cells, _, centre in tiles:
        power += (fields[:, cells].astype(np.float32) @ centre.astype(np.float32)) ** 2 / len(cells)
    first = int(np.argmax(sum(np.roll(power, -i) for i in range(_SPAN))))
    span = [(first + i) % FRAMES for i in range(_SPAN)]

    bits = 0.0
    for cells, samples, centre in tiles:
        # The cubic terms absorb the display and camera tone curves.
        predictors = np.c_[samples, centre**2, centre**3]
        predictors -= predictors.mean(axis=0)
        targets = fields[span][:, cells].T.astype(np.float64)
        targets -= targets.mean(axis=0)
        # Largest canonical correlation: the blend of the fields that the tile reconstructs best.
        rho2 = float(np.linalg.svd(np.linalg.qr(predictors)[0].T @ np.linalg.qr(targets)[0], compute_uv=False)[0]) ** 2
        n, p = predictors.shape
        distortion = min(max((1 - rho2) * (n - 1) / (n - p - _SPAN), 1e-6), 1.0)
        bits += len(cells) * max(0.0, -0.5 * math.log2(distortion) - _SHAPING)
    return bits / 1000
