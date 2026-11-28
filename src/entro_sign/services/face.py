import math
import tempfile
import threading
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import httpx
import numpy as np
from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from entro_sign import clock
from entro_sign.constants import FACE_CONSISTENCY_THRESHOLD
from entro_sign.models import FaceChallenge, User
from entro_sign.settings import get_settings

CENTER_MAX_YAW = 0.12
TURN_MIN_YAW = 0.18
STEP_SIGN = {"left": 1, "right": -1}

_MODELS = {
    "face_detection_yunet_2023mar.onnx": (
        "https://github.com/opencv/opencv_zoo/raw/main/models/"
        "face_detection_yunet/face_detection_yunet_2023mar.onnx"
    ),
    "face_recognition_sface_2021dec.onnx": (
        "https://github.com/opencv/opencv_zoo/raw/main/models/"
        "face_recognition_sface/face_recognition_sface_2021dec.onnx"
    ),
}
_model_lock = threading.Lock()
_engine_lock = threading.Lock()
_face_engine: "FaceEngine | None" = None


@dataclass
class LivenessResult:
    ok: bool
    message: str | None = None
    feature: np.ndarray | None = None
    center_frame: bytes | None = None
    poses: list[tuple[str, float]] = field(default_factory=list)
    consistency: list[float] = field(default_factory=list)


def _download_models(model_dir: Path) -> None:
    with _model_lock:
        model_dir.mkdir(parents=True, exist_ok=True)
        for filename, url in _MODELS.items():
            destination = model_dir / filename
            if destination.is_file():
                continue
            temporary: Path | None = None
            try:
                with httpx.stream("GET", url, follow_redirects=True, timeout=120) as response:
                    response.raise_for_status()
                    # Unique partial files also keep separate server processes from clobbering one another.
                    with tempfile.NamedTemporaryFile(
                        dir=model_dir, prefix=f"{filename}.", suffix=".part", delete=False
                    ) as file:
                        temporary = Path(file.name)
                        for chunk in response.iter_bytes():
                            file.write(chunk)
                temporary.replace(destination)
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)


class FaceEngine:
    def __init__(self, model_dir: Path | None = None) -> None:
        model_dir = model_dir if model_dir is not None else get_settings().data_dir / "models"
        _download_models(model_dir)
        self.detector = cv2.FaceDetectorYN.create(
            str(model_dir / "face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.8, 0.3, 5000
        )
        self.recognizer = cv2.FaceRecognizerSF.create(
            str(model_dir / "face_recognition_sface_2021dec.onnx"), ""
        )
        self._lock = threading.Lock()

    def _detect(self, img: np.ndarray) -> np.ndarray:
        height, width = img.shape[:2]
        self.detector.setInputSize((width, height))
        _, faces = self.detector.detect(img)
        return faces if faces is not None else np.empty((0, 15), dtype=np.float32)

    @staticmethod
    def _yaw(face: np.ndarray) -> float:
        eye_mid_x = (float(face[4]) + float(face[6])) / 2
        eye_dist = math.hypot(float(face[6]) - float(face[4]), float(face[7]) - float(face[5]))
        return (float(face[8]) - eye_mid_x) / eye_dist if eye_dist else math.nan

    def _feature(self, img: np.ndarray, face: np.ndarray) -> np.ndarray:
        aligned = self.recognizer.alignCrop(img, face)
        return self.recognizer.feature(aligned).astype(np.float32, copy=False).reshape(-1)

    def check_liveness(self, frames: list[bytes], steps: list[str]) -> LivenessResult:
        poses: list[tuple[str, float]] = []
        consistency: list[float] = []
        if len(frames) != len(steps) or steps.count("center") != 1:
            return LivenessResult(False, "动作不符合提示", poses=poses, consistency=consistency)
        center_feature = None
        center_frame = None
        turn_features = []
        with self._lock:
            for frame, step in zip(frames, steps):
                try:
                    image = cv2.imdecode(np.frombuffer(frame, np.uint8), cv2.IMREAD_COLOR)
                except cv2.error:
                    image = None
                if image is None:
                    return LivenessResult(False, "没有检测到人脸", center_feature, center_frame, poses=poses, consistency=consistency)
                faces = self._detect(image)
                if len(faces) == 0:
                    return LivenessResult(False, "没有检测到人脸", center_feature, center_frame, poses=poses, consistency=consistency)
                if len(faces) > 1:
                    return LivenessResult(False, "画面里有多张人脸", center_feature, center_frame, poses=poses, consistency=consistency)
                face = faces[0]
                yaw = self._yaw(face)
                poses.append((step, float(yaw)))
                if not math.isfinite(yaw):
                    return LivenessResult(False, "动作不符合提示", center_feature, center_frame, poses=poses, consistency=consistency)
                if step == "center":
                    pose_ok = abs(yaw) <= CENTER_MAX_YAW
                else:
                    sign = STEP_SIGN.get(step)
                    pose_ok = sign is not None and sign * yaw >= TURN_MIN_YAW
                if not pose_ok:
                    return LivenessResult(False, "动作不符合提示", center_feature, center_frame, poses=poses, consistency=consistency)
                feature = self._feature(image, face)
                if step == "center":
                    center_feature = feature
                    center_frame = frame
                else:
                    turn_features.append(feature)
            assert center_feature is not None
            for feature in turn_features:
                similarity = self.recognizer.match(
                    center_feature.reshape(1, -1), feature.reshape(1, -1), cv2.FaceRecognizerSF_FR_COSINE
                )
                consistency.append(float(similarity))
                if similarity < FACE_CONSISTENCY_THRESHOLD:
                    return LivenessResult(False, "动作不符合提示", center_feature, center_frame, poses=poses, consistency=consistency)
        return LivenessResult(True, None, center_feature, center_frame, poses=poses, consistency=consistency)

    def similarity(self, feature: np.ndarray, enrolled: bytes) -> float:
        enrolled_feature = np.frombuffer(enrolled, dtype=np.float32).reshape(1, -1)
        with self._lock:
            similarity = self.recognizer.match(
                feature.reshape(1, -1), enrolled_feature, cv2.FaceRecognizerSF_FR_COSINE
            )
        return float(similarity)


def get_face_engine() -> FaceEngine:
    global _face_engine
    with _engine_lock:
        if _face_engine is None:
            _face_engine = FaceEngine()
        return _face_engine


async def consume_challenge(db: AsyncSession, challenge_id: str, user: User) -> FaceChallenge:
    challenge = await db.scalar(
        update(FaceChallenge)
        .where(
            FaceChallenge.id == challenge_id,
            FaceChallenge.user_id == user.id,
            FaceChallenge.used.is_(False),
            FaceChallenge.expires_at > clock.now(),
        )
        .values(used=True)
        .returning(FaceChallenge)
    )
    if challenge is None:
        raise HTTPException(status_code=409, detail="验证已失效，请重试")
    # Commit before inference: a later liveness failure must not make the challenge reusable.
    await db.commit()
    return challenge
