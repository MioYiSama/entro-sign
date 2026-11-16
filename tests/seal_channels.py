"""Simulated optical and video channels for the check-in code.

`uv run python tests/seal_channels.py` prints the table quoted in docs/SEAL.md.
"""

import shutil
import subprocess
from typing import Any

import cv2
import numpy as np

from entro_sign.services.seal import FRAME_HZ, FRAMES, GRID, find_seals, measure, render

TOKEN = "ES2.12.356789012"
SEED = bytes(range(32))


def screen(frame: int, size: tuple[int, int] = (1920, 1080)) -> tuple[np.ndarray, int]:
    """The teacher's page showing `frame`, and the symbol's side in screen pixels."""
    cell = int(size[1] * 0.88) // GRID
    symbol = np.kron(render(TOKEN, SEED, frame), np.ones((cell, cell), np.uint8))
    side = symbol.shape[0]
    page = np.full((size[1], size[0]), 255, np.uint8)
    y, x = (size[1] - side) // 2, (size[0] - side) // 2
    page[y:y + side, x:x + side] = symbol
    return page, side


def camera(frames: list[int], rng: np.random.Generator, *, across: float, out: tuple[int, int] = (1920, 1080), yaw: float = 0.15,
           pitch: float = -0.1, roll: float = 0.05, blur: float = 1.0, noise: float = 2.0, ambient: float = 0.05, vignette: float = 0.0,
           k1: float = 0.0, denoise: bool = False, sharpen: float = 0.0, jpeg: int = 92, tear: float = 0.5, band: float = 0.0) -> np.ndarray:
    """A phone frame of the screen with the symbol `across` pixels wide.

    Two `frames` model the rolling shutter: rows fade from the first to the second
    over `band` of the picture height around `tear`.
    """
    pages = [screen(frame) for frame in frames]
    side = pages[0][1]
    hp, wp = pages[0][0].shape
    scale = across / side
    focal = 1.2 * max(out) / scale
    cy, sy, cx, sx, cz, sz = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll)
    rotation = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    corners = np.array([[0, 0], [wp, 0], [wp, hp], [0, hp]], np.float32)
    points = np.c_[corners - np.array([wp / 2, hp / 2]), np.zeros(4)] @ rotation.T
    projected = points[:, :2] * (focal / (focal + points[:, 2:3])) * scale + [out[0] / 2, out[1] / 2]
    warp = cv2.getPerspectiveTransform(corners, projected.astype(np.float32))
    shots = []
    for page, _ in pages:
        light = (page.astype(np.float32) / 255) ** 2.2
        light = (light + ambient) / (1 + ambient)
        if scale < 1:
            light = cv2.GaussianBlur(light, (0, 0), 0.5 / scale)
        shots.append(cv2.warpPerspective(light, warp, out, flags=cv2.INTER_LINEAR, borderValue=0.25))
    shot = shots[0]
    if len(shots) > 1:
        rows = np.arange(out[1], dtype=np.float32)[:, None] / out[1]
        alpha = np.clip((rows - tear) / max(band, 1e-6) + 0.5, 0, 1)
        shot = (1 - alpha) * shots[0] + alpha * shots[1]
    ys, xs = np.mgrid[0:out[1], 0:out[0]].astype(np.float32)
    if k1:
        nx, ny = (xs - out[0] / 2) / (out[0] / 2), (ys - out[1] / 2) / (out[0] / 2)
        stretch = 1 + k1 * (nx * nx + ny * ny)
        shot = cv2.remap(shot, nx * stretch * out[0] / 2 + out[0] / 2, ny * stretch * out[0] / 2 + out[1] / 2, cv2.INTER_LINEAR)
    shot = cv2.GaussianBlur(shot, (0, 0), blur)
    if vignette:
        shot = shot * (1 - vignette * (((xs - out[0] * 0.3) / out[0]) ** 2 + ((ys - out[1] * 0.4) / out[0]) ** 2) * 4)
    shot = shot + rng.normal(0, 1, shot.shape).astype(np.float32) * (noise / 255) * np.sqrt(np.maximum(shot, 0.02) * 2)
    image = np.clip(shot, 0, 1) ** (1 / 2.2) * 255
    if denoise:
        image = cv2.bilateralFilter(image, 5, 12, 2)
    if sharpen:
        image = image + sharpen * (image - cv2.GaussianBlur(image, (0, 0), 1.2))
    return cv2.imencode(".jpg", np.clip(image, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, jpeg])[1]


CODECS = {
    "h264": lambda kbps: ["-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency", "-b:v", f"{kbps}k", "-maxrate", f"{kbps}k", "-bufsize", f"{kbps}k", "-g", "300"],
    "hevc": lambda kbps: ["-c:v", "libx265", "-preset", "fast", "-tune", "zerolatency", "-b:v", f"{kbps}k", "-x265-params", f"vbv-maxrate={kbps}:vbv-bufsize={kbps}:keyint=300:log-level=error"],
    "av1": lambda kbps: ["-c:v", "libsvtav1", "-preset", "8", "-b:v", f"{kbps}k", "-g", "300", "-svtav1-params", "rc=2:pred-struct=1"],
}


def relay(codec: str, kbps: int, *, size: tuple[int, int] = (1280, 720), fps: int = 30, seconds: float = 2.0) -> tuple[list[np.ndarray], float]:
    """Decoded frames of a stream filming the screen, and the bitrate the encoder really spent.

    The source is as kind to the relay as it gets: the symbol fills the picture, every
    video frame catches one whole field, and there is no tilt, tear or second camera.
    """
    rng = np.random.default_rng(0)
    width, height = size
    raw = bytearray()
    count = round(fps * seconds)
    for i in range(count):
        page, side = screen(i * FRAME_HZ // fps % FRAMES)
        factor = height * 0.92 / side
        page = cv2.resize(page, None, fx=factor, fy=factor, interpolation=cv2.INTER_AREA)
        y, x = (page.shape[0] - height) // 2, (page.shape[1] - width) // 2
        picture = cv2.GaussianBlur(page[y:y + height, x:x + width].astype(np.float32), (0, 0), 0.6) + rng.normal(0, 1, (height, width))
        raw += np.clip(picture, 0, 255).astype(np.uint8).tobytes()
    encoded = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
                              *CODECS[codec](kbps), "-pix_fmt", "yuv420p", "-f", "matroska", "-"], input=bytes(raw), capture_output=True, check=True).stdout
    decoded = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "-", "-f", "rawvideo", "-pix_fmt", "gray", "-"], input=encoded, capture_output=True, check=True).stdout
    return list(np.frombuffer(decoded, np.uint8).reshape(-1, height, width)), len(encoded) * 8 / seconds / 1000


def kbits(image: np.ndarray, seed: bytes = SEED) -> float:
    """What the server would measure for an encoded image (0 when it finds no header)."""
    gray, found = find_seals(image.tobytes())
    return max((measure(gray, quad, seed) for _, quad in found), default=0.0)


def relay_kbits(codec: str, kbps: int, **kwargs) -> tuple[float, float]:
    """The best frame a relay could pick out of its stream, and the stream's real bitrate."""
    frames, spent = relay(codec, kbps, **kwargs)
    # Skip the first half second while the rate control settles.
    return max(kbits(cv2.imencode(".png", frame)[1]) for frame in frames[len(frames) // 4:]), spent


def main() -> None:
    cases: dict[str, dict[str, Any]] = {
        "sharp": {},
        "torn": {"frames": [7, 8], "band": 0.02},
        "blended": {"frames": [7, 8], "band": 50.0},
        "soft focus": {"blur": 1.6},
        "dim room": {"noise": 5.0, "ambient": 0.2},
        "phone ISP": {"denoise": True, "sharpen": 0.8, "vignette": 0.3, "k1": 0.03},
        "steep angle": {"yaw": 0.45, "pitch": -0.25, "roll": 0.3},
    }
    widths = (350, 450, 550, 700, 900)
    print("camera, kbit by symbol width in a 1080p frame")
    print(f"{'':12s}" + "".join(f"{w:>7d}" for w in widths))
    for name, case in cases.items():
        frames = case.pop("frames", [7])
        print(f"{name:12s}" + "".join(f"{kbits(camera(frames, np.random.default_rng(1), across=w, **case)):7.1f}" for w in widths))
    if shutil.which("ffmpeg") is None:
        return
    print("\nrelay, kbit of the best frame (kbps really spent)")
    for fps in (30, 15):
        for size in ((1280, 720), (1920, 1080)):
            for codec in CODECS:
                cells = []
                for kbps in (1000, 2000, 4000, 8000):
                    best, spent = relay_kbits(codec, kbps, size=size, fps=fps)
                    cells.append(f"{best:6.1f} ({spent:5.0f})")
                print(f"{codec:5s}{size[1]:5d}p{fps:3d}fps  " + "  ".join(cells), flush=True)


if __name__ == "__main__":
    main()
