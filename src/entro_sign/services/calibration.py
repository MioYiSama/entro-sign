import json
import logging
import threading
from pathlib import Path
from uuid import uuid4

from starlette.concurrency import run_in_threadpool

from entro_sign import clock
from entro_sign.settings import get_settings

_lock = threading.Lock()


def calibration_dir() -> Path:
    return get_settings().data_dir / "calibration"


def _append(sample: dict, image: bytes | None) -> None:
    try:
        with _lock:
            directory = calibration_dir()
            directory.mkdir(parents=True, exist_ok=True)
            if image is not None:
                scans = directory / "scans"
                scans.mkdir(parents=True, exist_ok=True)
                path = f"scans/{sample['id']}.jpg"
                (directory / path).write_bytes(image)
                sample["image"] = path
            with (directory / "samples.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(sample, ensure_ascii=False) + "\n")
    except OSError:
        logging.getLogger("uvicorn.error").warning("Could not write calibration sample", exc_info=True)


async def write(kind: str, user_agent: str | None, image: bytes | None = None, **fields) -> None:
    sample = {"id": uuid4().hex, "at": clock.now().isoformat(), "kind": kind, "user_agent": user_agent, **fields}
    await run_in_threadpool(_append, sample, image if get_settings().calibration_images else None)
