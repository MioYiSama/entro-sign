import hashlib
import shutil

import numpy as np
import pytest
from seal_channels import SEED, TOKEN, camera, kbits, relay_kbits

from entro_sign.services.seal import GRID, WINDOW, render
from entro_sign.settings import Settings

THRESHOLD = Settings().seal_min_kbits


def test_reference_frame() -> None:
    # src/lib/seal.test.ts pins the same digest: the screen and the server must agree on every cell.
    frame = render(TOKEN, SEED, 7)
    # Blank the header: QR encoders may pick different masks, only its text has to match.
    start = (GRID - WINDOW) // 2
    frame[start:start + WINDOW, start:start + WINDOW] = 255
    assert hashlib.sha256(frame.tobytes()).hexdigest() == "3d68fae7fad51cf6c338ad039d1a41f875d7b0840acb81f33243bf2bcafc34b6"


@pytest.mark.parametrize("case", [
    {"frames": [7], "across": 600},
    {"frames": [7, 8], "across": 600, "band": 0.02},  # shutter caught a field change
    {"frames": [7, 8], "across": 600, "band": 50.0},  # exposure spans two fields everywhere
    {"frames": [149, 0], "across": 600, "band": 0.3},  # ...across the wrap of the slot
    {"frames": [7], "across": 700, "yaw": 0.45, "pitch": -0.25, "roll": 1.6},  # sideways, from an aisle seat
    {"frames": [7], "across": 700, "noise": 5.0, "ambient": 0.2, "denoise": True, "sharpen": 0.8, "k1": 0.03},
])
def test_camera_frame_passes(case: dict) -> None:
    case = dict(case)
    assert kbits(camera(case.pop("frames"), np.random.default_rng(1), **case)) >= THRESHOLD


def test_field_of_another_slot_is_worth_nothing() -> None:
    assert kbits(camera([7], np.random.default_rng(1), across=900), seed=bytes(32)) < 1


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
@pytest.mark.parametrize(("fps", "kbps"), [(30, 2000), (15, 1000)])
def test_video_relay_fails(fps: int, kbps: int) -> None:
    best, spent = relay_kbits("h264", kbps, fps=fps, seconds=1.0)
    assert spent > 0.9 * kbps
    assert best < THRESHOLD
