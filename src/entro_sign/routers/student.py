import random
from datetime import timedelta
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi import Request as HTTPRequest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from entro_sign import clock
from entro_sign.auth import DB, Student, get_own_record, require_student, user_out
from entro_sign.constants import (
    CHALLENGE_TTL,
    FACE_CONSISTENCY_THRESHOLD,
    FACE_MATCH_THRESHOLD,
    FACTOR_WINDOW,
    LATE_WINDOW,
    LOCATION_ACCURACY_CAP_M,
    MAX_ATTEMPTS,
    QR_GRACE_S,
    QR_PERIOD_S,
)
from entro_sign.models import (
    Checkpoint,
    CheckpointKind,
    Course,
    Enrollment,
    FaceChallenge,
    FaceProfile,
    Lesson,
    Record,
    Request,
    RequestKind,
    RequestStatus,
    User,
)
from entro_sign.routers.files import own_upload, read_image, save_upload
from entro_sign.routers.teacher import cells_out, checkpoint_out, request_out
from entro_sign.schemas import (
    ActiveLesson,
    AppealIn,
    AttemptResult,
    ChallengeOut,
    JoinIn,
    LeaveIn,
    LocationIn,
    RecordOut,
    RequestBrief,
    RequestOut,
    StudentCourse,
    StudentCourseDetail,
    StudentLessonRow,
    UserOut,
)
from entro_sign.services import calibration
from entro_sign.services.attendance import (
    checkpoint_status,
    compute_lesson,
    has_leave,
    lesson_date,
)
from entro_sign.services.face import (
    CENTER_MAX_YAW,
    TURN_MIN_YAW,
    FaceEngine,
    consume_challenge,
    get_face_engine,
)
from entro_sign.services.geo import haversine_m
from entro_sign.services.seal import (
    find_seals,
    measure,
    parse_token,
    slot_open,
    slot_seed,
    symbol_px,
)
from entro_sign.settings import get_settings

router = APIRouter(prefix="/student", dependencies=[Depends(require_student)], tags=["student"])
ON_LEAVE = "这天已请假，不用签到"


async def enrolled_course(db: AsyncSession, course_id: int, student_id: int) -> Course:
    course = await db.get(Course, course_id)
    if course is None or await db.get(Enrollment, (course_id, student_id)) is None:
        raise HTTPException(404, "课程不存在")
    return course


async def record_out(db: AsyncSession, record: Record) -> RecordOut:
    cp = await db.get_one(Checkpoint, record.checkpoint_id)
    lesson = await db.get_one(Lesson, cp.lesson_id)
    course = await db.get_one(Course, lesson.course_id)
    requests = list(await db.scalars(select(Request).where(Request.record_id == record.id)))
    now = clock.now()
    return RecordOut(id=record.id, checkpoint=checkpoint_out(cp, now), lesson_id=lesson.id,
                     course_name=course.name, created_at=record.created_at,
                     deadline=record.created_at + FACTOR_WINDOW, late=record.late,
                     face_ok=record.face_ok, face_attempts=record.face_attempts,
                     location_ok=record.location_ok, location_attempts=record.location_attempts,
                     distance_m=record.distance_m, status=checkpoint_status(cp, lesson, record, requests, now),
                     requests=[RequestBrief.model_validate(req) for req in requests])


async def student_course_out(db: AsyncSession, course: Course, student_id: int) -> StudentCourse:
    teacher = await db.get_one(User, course.teacher_id)
    lesson = await db.scalar(select(Lesson).where(Lesson.course_id == course.id, Lesson.ended_at.is_(None)))
    active = None
    now = clock.now()
    if lesson is not None:
        cps = list(await db.scalars(select(Checkpoint).where(Checkpoint.lesson_id == lesson.id).order_by(Checkpoint.id)))
        records = list(await db.scalars(select(Record).join(Checkpoint).where(
            Checkpoint.lesson_id == lesson.id, Record.student_id == student_id)))
        open_cp = next((cp for cp in cps if cp.opened_at <= now <= cp.closes_at), None)
        on_leave = await has_leave(db, student_id, course.id, lesson_date(lesson))
        late_cp = None if on_leave else next((cp for cp in cps if cp.kind == CheckpointKind.checkin
                                              and cp.closes_at < now <= cp.opened_at + LATE_WINDOW
                                              and all(r.checkpoint_id != cp.id for r in records)), None)
        active = ActiveLesson(lesson_id=lesson.id, started_at=lesson.started_at,
                              open_checkpoint=checkpoint_out(open_cp, now) if open_cp else None,
                              late_checkpoint_id=late_cp.id if late_cp else None,
                              late_until=late_cp.opened_at + LATE_WINDOW if late_cp else None,
                              on_leave=on_leave,
                              records=[await record_out(db, record) for record in records])
    return StudentCourse(id=course.id, name=course.name, teacher_name=teacher.display_name, active=active)


@router.post("/join", response_model=StudentCourse)
async def student_join_course(body: JoinIn, db: DB, student: Student) -> StudentCourse:
    course = await db.scalar(select(Course).where(Course.invite_code == body.invite_code.upper()))
    if course is None:
        raise HTTPException(404, "邀请码无效")
    if await db.get(Enrollment, (course.id, student.id)) is None:
        db.add(Enrollment(course_id=course.id, student_id=student.id, joined_at=clock.now()))
        await db.flush()
    return await student_course_out(db, course, student.id)


@router.get("/courses", response_model=list[StudentCourse])
async def student_list_courses(db: DB, student: Student) -> list[StudentCourse]:
    courses = await db.scalars(select(Course).join(Enrollment).where(Enrollment.student_id == student.id).order_by(Course.id))
    return [await student_course_out(db, course, student.id) for course in courses]


@router.get("/courses/{course_id}", response_model=StudentCourseDetail)
async def student_get_course(course_id: int, db: DB, student: Student) -> StudentCourseDetail:
    course = await enrolled_course(db, course_id, student.id)
    teacher = await db.get_one(User, course.teacher_id)
    lessons = await db.scalars(select(Lesson).where(Lesson.course_id == course_id).order_by(Lesson.started_at.desc()))
    rows = []
    for lesson in lessons:
        result = (await compute_lesson(db, lesson, [student.id], clock.now()))[student.id]
        rows.append(StudentLessonRow(lesson_id=lesson.id, started_at=lesson.started_at,
                                     ended_at=lesson.ended_at, status=result.status, checkpoints=cells_out(result)))
    return StudentCourseDetail(id=course.id, name=course.name, teacher_name=teacher.display_name, lessons=rows)


@router.post("/face/challenges", response_model=ChallengeOut)
async def face_new_challenge(db: DB, student: Student) -> ChallengeOut:
    challenge = FaceChallenge(id=uuid4().hex, user_id=student.id,
                              steps=["center", *random.sample(["left", "right"], 2)],
                              expires_at=clock.now() + CHALLENGE_TTL, used=False)
    db.add(challenge)
    await db.flush()
    return ChallengeOut.model_validate(challenge)


@router.post("/face/enroll", response_model=UserOut)
async def face_enroll(db: DB, student: Student, http: HTTPRequest, challenge_id: Annotated[str, Form()],
                      frames: Annotated[list[UploadFile], File()], engine: Annotated[FaceEngine, Depends(get_face_engine)]) -> UserOut:
    if await db.get(FaceProfile, student.id) is not None:
        raise HTTPException(409, "已录入人脸")
    challenge = await consume_challenge(db, challenge_id, student)
    result = await run_in_threadpool(engine.check_liveness, [await read_image(frame) for frame in frames], challenge.steps)
    await calibration.write("face", http.headers.get("user-agent"), student_id=student.id,
                            purpose="enroll", steps=challenge.steps, poses=[[s, y] for s, y in result.poses],
                            consistency=result.consistency, similarity=None, ok=result.ok, message=result.message,
                            thresholds={"center_max_yaw": CENTER_MAX_YAW, "turn_min_yaw": TURN_MIN_YAW,
                                        "consistency": FACE_CONSISTENCY_THRESHOLD, "match": FACE_MATCH_THRESHOLD})
    if not result.ok:
        raise HTTPException(422, result.message)
    assert result.center_frame is not None and result.feature is not None
    upload = await save_upload(db, student.id, result.center_frame, "image/jpeg")
    db.add(FaceProfile(user_id=student.id, embedding=result.feature.astype("float32").tobytes(),
                       upload_id=upload.id, created_at=clock.now()))
    await db.flush()
    return await user_out(db, student)


async def new_record(db: AsyncSession, checkpoint_id: int, student_id: int, *, late: bool) -> Record:
    record = Record(checkpoint_id=checkpoint_id, student_id=student_id, created_at=clock.now(), late=late)
    try:
        async with db.begin_nested():
            db.add(record)
            await db.flush()
    except IntegrityError:
        existing = await db.scalar(select(Record).where(Record.checkpoint_id == checkpoint_id, Record.student_id == student_id))
        if existing is None:
            raise
        return existing
    return record


@router.post("/scan", response_model=RecordOut)
async def student_scan(db: DB, student: Student, image: Annotated[UploadFile, File()], http: HTTPRequest) -> RecordOut:
    if await db.get(FaceProfile, student.id) is None:
        raise HTTPException(409, "请先录入人脸")
    data = await read_image(image)
    gray, seals = await run_in_threadpool(find_seals, data)
    ua = http.headers.get("user-agent")
    photo: bytes | None = data
    common = {"student_id": student.id, "width": int(gray.shape[1]), "height": int(gray.shape[0])}
    if not seals:
        await calibration.write("scan", ua, image=photo, outcome="no_code", **common)
        raise HTTPException(422, "没有识别到二维码")
    now = clock.now()
    cp = None
    live = False
    for text, quad in seals:
        parsed = parse_token(text)
        if parsed is None:
            continue
        candidate = await db.get(Checkpoint, parsed[0])
        if candidate is None:
            continue
        slot_age_s = round(now.timestamp() - parsed[1] * QR_PERIOD_S, 2)
        if not slot_open(candidate, parsed[1], now):
            await calibration.write("scan", ua, image=photo, outcome="expired", checkpoint_id=candidate.id,
                                    slot=parsed[1], slot_age_s=slot_age_s, **common)
            photo = None
            continue
        live = True
        kbits = await run_in_threadpool(measure, gray, quad, slot_seed(candidate, parsed[1]))
        threshold = get_settings().seal_min_kbits
        await calibration.write("scan", ua, image=photo, outcome="accepted" if kbits >= threshold else "too_little",
                                checkpoint_id=candidate.id, slot=parsed[1], slot_age_s=slot_age_s,
                                kbits=round(kbits, 2), threshold=threshold, symbol_px=round(symbol_px(quad), 1), **common)
        photo = None
        if kbits >= threshold:
            cp = candidate
            break
    if cp is None:
        raise HTTPException(422, "画面不够清晰，请靠近屏幕重拍" if live else "二维码已过期")
    lesson = await db.get_one(Lesson, cp.lesson_id)
    if lesson.ended_at is not None or now > cp.closes_at + timedelta(seconds=QR_GRACE_S):
        raise HTTPException(409, "本次签到已结束")
    if await db.get(Enrollment, (lesson.course_id, student.id)) is None:
        raise HTTPException(403, "你不在这门课程中")
    if await has_leave(db, student.id, lesson.course_id, lesson_date(lesson)):
        raise HTTPException(409, ON_LEAVE)
    record = await db.scalar(select(Record).where(Record.checkpoint_id == cp.id, Record.student_id == student.id))
    if record is None:
        record = await new_record(db, cp.id, student.id, late=False)
    return await record_out(db, record)


@router.post("/checkpoints/{checkpoint_id}/late", response_model=RecordOut)
async def student_late_join(checkpoint_id: int, db: DB, student: Student) -> RecordOut:
    cp = await db.get(Checkpoint, checkpoint_id)
    lesson = await db.get(Lesson, cp.lesson_id) if cp is not None else None
    now = clock.now()
    if (cp is None or lesson is None or lesson.ended_at is not None or cp.kind != CheckpointKind.checkin
            or not cp.closes_at < now <= cp.opened_at + LATE_WINDOW
            or await db.get(Enrollment, (lesson.course_id, student.id)) is None
            or await db.get(FaceProfile, student.id) is None
            or await db.scalar(select(Record.id).where(Record.checkpoint_id == cp.id, Record.student_id == student.id)) is not None):
        raise HTTPException(409, "现在不能迟到签到")
    if await has_leave(db, student.id, lesson.course_id, lesson_date(lesson)):
        raise HTTPException(409, ON_LEAVE)
    return await record_out(db, await new_record(db, cp.id, student.id, late=True))


@router.get("/records/{record_id}", response_model=RecordOut)
async def student_get_record(record_id: int, db: DB, student: Student) -> RecordOut:
    return await record_out(db, await get_own_record(db, record_id, student))


def ensure_factor_open(record: Record, field: str) -> None:
    if getattr(record, field) is not None:
        raise HTTPException(409, "这一项已经完成")
    if clock.now() > record.created_at + FACTOR_WINDOW:
        raise HTTPException(409, "已超过完成时限")


async def maybe_create_late_request(db: AsyncSession, record: Record) -> None:
    if record.late and record.face_ok is not None and record.location_ok is not None:
        existing = await db.scalar(select(Request.id).where(Request.record_id == record.id, Request.kind == RequestKind.late))
        if existing is None:
            db.add(Request(student_id=record.student_id, kind=RequestKind.late, status=RequestStatus.pending,
                           record_id=record.id, reason="", created_at=clock.now()))
    await db.flush()


@router.post("/records/{record_id}/face", response_model=AttemptResult)
async def student_verify_face(record_id: int, db: DB, student: Student, http: HTTPRequest, challenge_id: Annotated[str, Form()],
                              frames: Annotated[list[UploadFile], File()], engine: Annotated[FaceEngine, Depends(get_face_engine)]) -> AttemptResult:
    record = await get_own_record(db, record_id, student)
    ensure_factor_open(record, "face_ok")
    profile = await db.get(FaceProfile, student.id)
    if profile is None:
        raise HTTPException(409, "请先录入人脸")
    challenge = await consume_challenge(db, challenge_id, student)
    result = await run_in_threadpool(engine.check_liveness, [await read_image(frame) for frame in frames], challenge.steps)
    ok = result.ok
    message = result.message
    similarity = None
    if ok:
        assert result.feature is not None
        similarity = await run_in_threadpool(engine.similarity, result.feature, profile.embedding)
        ok = similarity >= FACE_MATCH_THRESHOLD
        if not ok:
            message = "与录入的人脸不匹配"
    await calibration.write("face", http.headers.get("user-agent"), student_id=student.id,
                            purpose="verify", steps=challenge.steps, poses=[[s, y] for s, y in result.poses],
                            consistency=result.consistency, similarity=None if similarity is None else round(float(similarity), 4),
                            ok=ok, message=message, thresholds={"center_max_yaw": CENTER_MAX_YAW,
                            "turn_min_yaw": TURN_MIN_YAW, "consistency": FACE_CONSISTENCY_THRESHOLD, "match": FACE_MATCH_THRESHOLD})
    record.face_attempts += 1
    if ok or record.face_attempts >= MAX_ATTEMPTS:
        record.face_ok = ok
    if result.center_frame is not None:
        upload = await save_upload(db, student.id, result.center_frame, "image/jpeg")
        record.face_upload_id = upload.id
    await maybe_create_late_request(db, record)
    return AttemptResult(record=await record_out(db, record), ok=ok, message=message)


@router.post("/records/{record_id}/location", response_model=AttemptResult)
async def student_verify_location(record_id: int, body: LocationIn, db: DB, student: Student) -> AttemptResult:
    record = await get_own_record(db, record_id, student)
    ensure_factor_open(record, "location_ok")
    cp = await db.get_one(Checkpoint, record.checkpoint_id)
    lesson = await db.get_one(Lesson, cp.lesson_id)
    distance = haversine_m(lesson.lat, lesson.lng, body.lat, body.lng)
    ok = distance <= lesson.radius_m + min(body.accuracy, LOCATION_ACCURACY_CAP_M)
    record.distance_m = distance
    record.location_attempts += 1
    if ok or record.location_attempts >= MAX_ATTEMPTS:
        record.location_ok = ok
    await maybe_create_late_request(db, record)
    message = None if ok else f"不在签到范围内（距离 {round(distance)} 米）"
    return AttemptResult(record=await record_out(db, record), ok=ok, message=message)


@router.post("/records/{record_id}/requests", response_model=RequestOut)
async def student_appeal(record_id: int, body: AppealIn, db: DB, student: Student) -> RequestOut:
    record = await get_own_record(db, record_id, student)
    failed = record.face_ok if body.kind == "face" else record.location_ok
    other = record.location_ok if body.kind == "face" else record.face_ok
    if record.late or failed is not False or other is not True:
        raise HTTPException(409, "当前状态不能申请")
    if await db.scalar(select(Request.id).where(Request.record_id == record.id, Request.kind == RequestKind(body.kind))) is not None:
        raise HTTPException(409, "已经提交过申请")
    if body.upload_id is not None:
        await own_upload(db, body.upload_id, student.id)
    req = Request(student_id=student.id, kind=RequestKind(body.kind), status=RequestStatus.pending,
                  record_id=record.id, reason=body.reason, upload_id=body.upload_id, created_at=clock.now())
    db.add(req)
    await db.flush()
    return await request_out(db, req)


@router.post("/leaves", response_model=RequestOut)
async def student_request_leave(body: LeaveIn, db: DB, student: Student) -> RequestOut:
    await enrolled_course(db, body.course_id, student.id)
    await own_upload(db, body.upload_id, student.id)
    if await has_leave(db, student.id, body.course_id, body.date):
        raise HTTPException(409, "这一天已经请过假")
    req = Request(student_id=student.id, kind=RequestKind.leave, status=RequestStatus.pending,
                  course_id=body.course_id, date=body.date, reason=body.reason,
                  upload_id=body.upload_id, created_at=clock.now())
    db.add(req)
    await db.flush()
    return await request_out(db, req)


@router.get("/requests", response_model=list[RequestOut])
async def student_list_requests(db: DB, student: Student) -> list[RequestOut]:
    requests = await db.scalars(select(Request).where(Request.student_id == student.id).order_by(Request.created_at.desc()))
    return [await request_out(db, req) for req in requests]
