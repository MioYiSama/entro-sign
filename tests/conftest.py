from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from entro_sign import app, clock
from entro_sign.services.face import LivenessResult, get_face_engine
from entro_sign.services.seal import render
from entro_sign.settings import get_settings


@dataclass
class FakeClock:
    value: datetime = datetime(2026, 11, 15, 2, 0, tzinfo=UTC)

    def advance(self, **kwargs: float) -> None:
        self.value += timedelta(**kwargs)


class FakeFaceEngine:
    similarity_result = 1.0

    def check_liveness(self, frames: list[bytes], steps: list[str]) -> LivenessResult:
        return LivenessResult(True, None, np.ones(128, dtype=np.float32), frames[0],
                              poses=[(s, 0.0) for s in steps], consistency=[1.0] * (len(steps) - 1))

    def similarity(self, feature: np.ndarray, enrolled: bytes) -> float:
        return self.similarity_result


def image_bytes() -> bytes:
    ok, encoded = cv2.imencode(".jpg", np.full((16, 16, 3), 128, dtype=np.uint8))
    assert ok
    return encoded.tobytes()


def seal_image(qr: dict, blur: float = 0) -> bytes:
    """A straight-on capture of one frame of the code a teacher's screen would show."""
    image = np.kron(render(qr["token"], bytes.fromhex(qr["seed"]), 3), np.ones((4, 4), np.uint8))
    image = cv2.copyMakeBorder(image, 32, 32, 32, 32, cv2.BORDER_CONSTANT, value=255)
    if blur:
        image = cv2.GaussianBlur(image, (0, 0), blur)
    ok, encoded = cv2.imencode(".png", image)
    assert ok
    return encoded.tobytes()


def checked(response, status=200):
    assert response.status_code == status, response.text
    return response.json() if response.content else None


@dataclass
class Harness:
    teacher: TestClient
    student: TestClient
    anonymous: TestClient
    time: FakeClock
    face: FakeFaceEngine

    def register(self) -> None:
        checked(self.teacher.post("/api/auth/register", json={"username": "teacher", "password": "password123", "display_name": "教师", "role": "teacher", "teacher_code": "T0"}))
        checked(self.student.post("/api/auth/register", json={"username": "student", "password": "password123", "display_name": "学生", "role": "student", "student_no": "S001"}))

    def course(self) -> dict:
        self.register()
        course = checked(self.teacher.post("/api/teacher/courses", json={"name": "高等数学"}))
        checked(self.student.post("/api/student/join", json={"invite_code": course["invite_code"].lower()}))
        return course

    def frames(self) -> dict:
        challenge = checked(self.student.post("/api/student/face/challenges"))
        return {"data": {"challenge_id": challenge["id"]}, "files": [("frames", ("frame.jpg", image_bytes(), "image/jpeg")) for _ in challenge["steps"]]}

    def enroll(self) -> None:
        result = checked(self.student.post("/api/student/face/enroll", **self.frames()))
        assert result["face_enrolled"]

    def lesson(self, course_id: int, duration_s: int = 60) -> dict:
        return checked(self.teacher.post(f"/api/teacher/courses/{course_id}/lessons", json={"lat": 0, "lng": 0, "radius_m": 100, "duration_s": duration_s}))

    def scan(self, checkpoint_id: int) -> dict:
        qr = checked(self.teacher.get(f"/api/teacher/checkpoints/{checkpoint_id}/qr"))
        return checked(self.student.post("/api/student/scan", files={"image": ("qr.png", seal_image(qr), "image/png")}))

    def setup_record(self) -> tuple[dict, dict, dict]:
        course = self.course()
        self.enroll()
        lesson = self.lesson(course["id"])
        record = self.scan(lesson["checkpoints"][0]["id"])
        return course, lesson, record

    def verify_face(self, record_id: int) -> dict:
        return checked(self.student.post(f"/api/student/records/{record_id}/face", **self.frames()))

    def location(self, record_id: int, lat: float = 0) -> dict:
        return checked(self.student.post(f"/api/student/records/{record_id}/location", json={"lat": lat, "lng": 0, "accuracy": 0}))

    def status(self, lesson_id: int) -> str:
        return checked(self.teacher.get(f"/api/teacher/lessons/{lesson_id}"))["roster"][0]["status"]


@pytest.fixture
def h(tmp_path, monkeypatch) -> Iterator[Harness]:
    monkeypatch.setenv("ENTRO_SIGN_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("ENTRO_SIGN_TEACHER_CODE", "T0")
    get_settings.cache_clear()
    time = FakeClock()
    monkeypatch.setattr(clock, "now", lambda: time.value)
    face = FakeFaceEngine()
    app.dependency_overrides[get_face_engine] = lambda: face
    try:
        with TestClient(app):
            # Independent cookie jars share the one application lifespan above.
            teacher = TestClient(app)
            student = TestClient(app)
            anonymous = TestClient(app)
            try:
                yield Harness(teacher, student, anonymous, time, face)
            finally:
                teacher.close()
                student.close()
                anonymous.close()
    finally:
        app.dependency_overrides.clear()
        get_settings.cache_clear()
