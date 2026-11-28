import csv
import io
import json
import os
from datetime import datetime, timedelta
from urllib.parse import quote
from zoneinfo import ZoneInfo

import cv2
import numpy as np
import pytest
from conftest import Harness, checked, image_bytes, seal_image
from fastapi.testclient import TestClient

from entro_sign import app
from entro_sign.constants import QR_GRACE_S, QR_PERIOD_S
from entro_sign.models import Checkpoint, CheckpointKind
from entro_sign.services.seal import make_seal, parse_token, slot_open, slot_seed
from entro_sign.settings import get_settings


def test_qr_window(h: Harness) -> None:
    now = h.time.value
    cp = Checkpoint(id=7, lesson_id=1, kind=CheckpointKind.checkin, opened_at=now,
                    closes_at=now + timedelta(minutes=5), secret=os.urandom(32))
    token, seed, refresh = make_seal(cp, now)
    parsed = parse_token(token)
    assert parsed is not None
    checkpoint_id, slot = parsed
    assert checkpoint_id == cp.id
    assert seed == slot_seed(cp, slot)
    assert 0 < refresh <= QR_PERIOD_S * 1000
    assert slot_open(cp, slot, now)
    slot_end = now.fromtimestamp((slot + 1) * QR_PERIOD_S, now.tzinfo)
    assert slot_open(cp, slot, slot_end + timedelta(seconds=QR_GRACE_S))
    assert not slot_open(cp, slot, slot_end + timedelta(seconds=QR_GRACE_S, microseconds=1))
    later, later_seed, _ = make_seal(cp, now + timedelta(seconds=QR_PERIOD_S))
    future = parse_token(later)
    assert future is not None and later_seed != seed
    assert not slot_open(cp, future[1], now)


def test_scan_needs_the_field(h: Harness) -> None:
    course = h.course()
    h.enroll()
    cp = h.lesson(course["id"])["checkpoints"][0]["id"]
    qr = checked(h.teacher.get(f"/api/teacher/checkpoints/{cp}/qr"))

    def scan(image: bytes, status: int) -> dict:
        return checked(h.student.post("/api/student/scan", files={"image": ("qr.png", image, "image/png")}), status)

    # The header alone still reads, but the field around it has to survive too.
    assert scan(seal_image(qr, blur=4), 422)["detail"] == "画面不够清晰，请靠近屏幕重拍"
    # A field from another slot is worth nothing, however sharp.
    assert scan(seal_image({**qr, "seed": "00" * 32}), 422)["detail"] == "画面不够清晰，请靠近屏幕重拍"
    h.time.advance(seconds=QR_PERIOD_S + QR_GRACE_S + 1)
    assert scan(seal_image(qr), 422)["detail"] == "二维码已过期"


def samples() -> list[dict]:
    path = get_settings().data_dir / "calibration" / "samples.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_scan_samples(h: Harness) -> None:
    course = h.course()
    h.enroll()
    cp = h.lesson(course["id"])["checkpoints"][0]["id"]
    qr = checked(h.teacher.get(f"/api/teacher/checkpoints/{cp}/qr"))
    blurred = seal_image(qr, blur=4)
    image = cv2.imdecode(np.frombuffer(blurred, np.uint8), cv2.IMREAD_GRAYSCALE)
    assert image is not None
    checked(h.student.post("/api/student/scan", files={"image": ("qr.png", blurred, "image/png")}), 422)
    sample = samples()[-1]
    assert sample["kind"] == "scan" and sample["outcome"] == "too_little"
    assert sample["kbits"] < sample["threshold"] and sample["symbol_px"] > 0
    assert (sample["height"], sample["width"]) == image.shape
    checked(h.student.post("/api/student/scan", files={"image": ("qr.png", seal_image(qr), "image/png")}))
    sample = samples()[-1]
    assert sample["outcome"] == "accepted" and sample["kbits"] >= sample["threshold"]
    result = checked(h.student.post("/api/student/scan", files={"image": ("blank.jpg", image_bytes(), "image/jpeg")}), 422)
    assert result["detail"] == "没有识别到二维码" and samples()[-1]["outcome"] == "no_code"
    assert all("image" not in sample for sample in samples())
    assert not (get_settings().data_dir / "calibration" / "scans").exists()


def test_scan_images_opt_in(h: Harness, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENTRO_SIGN_CALIBRATION_IMAGES", "true")
    get_settings.cache_clear()
    course = h.course()
    h.enroll()
    cp = h.lesson(course["id"])["checkpoints"][0]["id"]
    qr = checked(h.teacher.get(f"/api/teacher/checkpoints/{cp}/qr"))
    image = seal_image(qr)
    checked(h.student.post("/api/student/scan", files={"image": ("qr.png", image, "image/png")}))
    sample = samples()[-1]
    assert sample["image"] == f"scans/{sample['id']}.jpg"
    assert (get_settings().data_dir / "calibration" / sample["image"]).read_bytes() == image


def test_face_samples(h: Harness) -> None:
    _, _, record = h.setup_record()
    h.face.similarity_result = 0.0
    assert not h.verify_face(record["id"])["ok"]
    face_samples = [sample for sample in samples() if sample["kind"] == "face"]
    assert [sample["purpose"] for sample in face_samples] == ["enroll", "verify"]
    verify = face_samples[-1]
    assert verify["similarity"] == 0.0 and verify["ok"] is False
    assert verify["message"] == "与录入的人脸不匹配" and len(verify["poses"]) == 3


def test_full_flow_present(h: Harness) -> None:
    course, lesson, record = h.setup_record()
    assert h.scan(record["checkpoint"]["id"])["id"] == record["id"]
    assert h.verify_face(record["id"])["ok"]
    result = h.location(record["id"])
    assert result["ok"] and result["record"]["status"] == "success"
    assert h.status(lesson["id"]) == "present"
    checked(h.teacher.post(f"/api/teacher/lessons/{lesson['id']}/end"))
    assert h.status(lesson["id"]) == "present"
    history = checked(h.student.get(f"/api/student/courses/{course['id']}"))
    assert history["lessons"][0]["status"] == "present"


def test_location_appeal(h: Harness) -> None:
    course, lesson, record = h.setup_record()
    for approve in (True, False):
        assert h.verify_face(record["id"])["ok"]
        for _ in range(3):
            failed = h.location(record["id"], lat=0.05)
            assert not failed["ok"]
        assert failed["record"]["location_ok"] is False
        assert failed["record"]["status"] == "failed"
        appeal = checked(h.student.post(f"/api/student/records/{record['id']}/requests", json={"kind": "location", "reason": "定位偏差"}))
        assert h.status(lesson["id"]) == "pending"
        checked(h.teacher.post(f"/api/teacher/requests/{appeal['id']}/review", json={"approve": approve}))
        assert h.status(lesson["id"]) == ("present" if approve else "absent")
        if approve:
            checked(h.teacher.post(f"/api/teacher/lessons/{lesson['id']}/end"))
            lesson = h.lesson(course["id"])
            record = h.scan(lesson["checkpoints"][0]["id"])


def test_both_fail_no_appeal(h: Harness) -> None:
    _, lesson, record = h.setup_record()
    h.face.similarity_result = 0.0
    for _ in range(3):
        assert not h.verify_face(record["id"])["ok"]
        assert not h.location(record["id"], lat=0.05)["ok"]
    assert h.status(lesson["id"]) == "absent"
    for kind in ("face", "location"):
        checked(h.student.post(f"/api/student/records/{record['id']}/requests", json={"kind": kind, "reason": "申请"}), 409)


def test_late_join(h: Harness) -> None:
    course = h.course()
    h.enroll()
    lesson = h.lesson(course["id"])
    cp = lesson["checkpoints"][0]["id"]
    h.time.advance(minutes=10)
    active = checked(h.student.get("/api/student/courses"))[0]["active"]
    assert active["late_checkpoint_id"] == cp
    record = checked(h.student.post(f"/api/student/checkpoints/{cp}/late"))
    assert record["late"]
    h.verify_face(record["id"])
    result = h.location(record["id"])
    assert result["record"]["status"] == "pending"
    requests = checked(h.teacher.get("/api/teacher/requests", params={"status": "pending"}))
    assert len(requests) == 1 and requests[0]["kind"] == "late"
    checked(h.teacher.post(f"/api/teacher/requests/{requests[0]['id']}/review", json={"approve": True}))
    assert h.status(lesson["id"]) == "late"
    checked(h.teacher.post(f"/api/teacher/lessons/{lesson['id']}/end"))
    lesson = h.lesson(course["id"])
    h.time.advance(minutes=16)
    checked(h.student.post(f"/api/student/checkpoints/{lesson['checkpoints'][0]['id']}/late"), 409)


def test_checkpoint_rules(h: Harness) -> None:
    _, lesson, record = h.setup_record()
    h.verify_face(record["id"])
    h.location(record["id"])
    path = f"/api/teacher/lessons/{lesson['id']}/checkpoints"
    checked(h.teacher.post(path, json={"kind": "recheck", "duration_s": 30}), 409)
    checked(h.teacher.post(f"/api/teacher/checkpoints/{record['checkpoint']['id']}/close"))
    recheck = checked(h.teacher.post(path, json={"kind": "recheck", "duration_s": 30}))
    # The checkpoint response is a CheckpointOut.
    checked(h.teacher.post(f"/api/teacher/checkpoints/{recheck['id']}/close"))
    checkout = checked(h.teacher.post(path, json={"kind": "checkout", "duration_s": 30}))
    checked(h.teacher.post(f"/api/teacher/checkpoints/{checkout['id']}/close"))
    checked(h.teacher.post(path, json={"kind": "checkout", "duration_s": 30}), 409)
    checked(h.teacher.post(path, json={"kind": "recheck", "duration_s": 30}), 409)
    checked(h.teacher.post(f"/api/teacher/lessons/{lesson['id']}/end"))
    h.time.advance(seconds=QR_GRACE_S + 1)
    assert h.status(lesson["id"]) == "absent"


def test_leave(h: Harness) -> None:
    course = h.course()
    upload = checked(h.student.post("/api/uploads", files={"file": ("proof.jpg", image_bytes(), "image/jpeg")}))
    date = h.time.value.astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat()
    leave = checked(h.student.post("/api/student/leaves", json={"course_id": course["id"], "date": date, "reason": "身体不适", "upload_id": upload["id"]}))
    h.enroll()
    lesson = h.lesson(course["id"])
    cp = lesson["checkpoints"][0]["id"]
    # A pending leave already exempts the student: no scan, no late join, and missed check-ins aren't absences.
    qr = checked(h.teacher.get(f"/api/teacher/checkpoints/{cp}/qr"))
    checked(h.student.post("/api/student/scan", files={"image": ("qr.png", seal_image(qr), "image/png")}), 409)
    checked(h.teacher.post(f"/api/teacher/checkpoints/{cp}/close"))
    h.time.advance(minutes=1)
    active = checked(h.student.get("/api/student/courses"))[0]["active"]
    assert active["on_leave"] and active["late_checkpoint_id"] is None
    checked(h.student.post(f"/api/student/checkpoints/{cp}/late"), 409)
    h.time.advance(minutes=15)
    assert h.status(lesson["id"]) == "pending"
    checked(h.teacher.post(f"/api/teacher/requests/{leave['id']}/review", json={"approve": True}))
    assert h.status(lesson["id"]) == "leave"
    checked(h.student.post("/api/student/leaves", json={"course_id": course["id"], "date": date, "reason": "身体不适", "upload_id": upload["id"]}), 409)


def test_override(h: Harness) -> None:
    course = h.course()
    lesson = h.lesson(course["id"])
    checked(h.teacher.post(f"/api/teacher/lessons/{lesson['id']}/end"))
    h.time.advance(minutes=16)
    assert h.status(lesson["id"]) == "absent"
    student = checked(h.student.get("/api/auth/me"))
    path = f"/api/teacher/lessons/{lesson['id']}/students/{student['id']}/override"
    checked(h.teacher.put(path, json={"status": "absent", "note": "缺勤"}))
    assert h.status(lesson["id"]) == "absent"
    checked(h.teacher.put(path, json={"status": "present", "note": "已核实"}))
    assert h.status(lesson["id"]) == "present"
    checked(h.teacher.delete(path), 204)
    assert h.status(lesson["id"]) == "absent"


def test_export_attendance(h: Harness) -> None:
    course, lesson1, record = h.setup_record()
    h.verify_face(record["id"])
    h.location(record["id"])
    checked(h.teacher.post(f"/api/teacher/lessons/{lesson1['id']}/end"))
    other = TestClient(app)
    try:
        checked(other.post("/api/auth/register", json={"username": "student_b", "password": "password123", "display_name": "=1+1", "role": "student", "student_no": "S002"}))
        checked(other.post("/api/student/join", json={"invite_code": course["invite_code"]}))
        lesson2 = h.lesson(course["id"])
        checked(h.teacher.post(f"/api/teacher/lessons/{lesson2['id']}/end"))
        h.time.advance(minutes=16)
        url = f"/api/teacher/courses/{course['id']}/attendance.csv"
        response = h.teacher.get(url)
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/csv")
        assert quote("高等数学-考勤.csv") in response.headers["content-disposition"]
        text = response.content.decode("utf-8")
        assert text.startswith("\ufeff")
        rows = list(csv.reader(io.StringIO(text[1:])))
        assert rows[0][:2] == ["学号", "姓名"]
        assert rows[0][-5:] == ["出勤", "迟到", "请假", "缺勤", "待定"]
        assert rows[0][2] == datetime.fromisoformat(lesson1["started_at"]).astimezone(ZoneInfo("Asia/Shanghai")).strftime("%m-%d %H:%M")
        assert rows[1] == ["S001", "学生", "出勤", "缺勤", "1", "0", "0", "1", "0"]
        assert rows[2] == ["S002", "'=1+1", "缺勤", "缺勤", "0", "0", "0", "2", "0"]
        checked(h.student.get(url), 403)
    finally:
        other.close()
    other_teacher = TestClient(app)
    try:
        checked(other_teacher.post("/api/auth/register", json={"username": "teacher_b", "password": "password123", "display_name": "教师B", "role": "teacher", "teacher_code": "T0"}))
        checked(other_teacher.get(url), 404)
    finally:
        other_teacher.close()


def test_rbac(h: Harness) -> None:
    course = h.course()
    checked(h.student.get("/api/teacher/courses"), 403)
    checked(h.anonymous.get("/api/teacher/courses"), 401)
    checked(h.anonymous.post("/api/auth/register", json={"username": "badteacher", "password": "password123", "display_name": "无权限", "role": "teacher"}), 403)
    other = TestClient(app)
    try:
        checked(other.post("/api/auth/register", json={"username": "teacher_b", "password": "password123", "display_name": "教师B", "role": "teacher", "teacher_code": "T0"}))
        checked(other.get(f"/api/teacher/courses/{course['id']}"), 404)
    finally:
        other.close()
