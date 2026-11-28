import csv
import io
import os
import secrets
from collections.abc import Sequence
from datetime import datetime, timedelta
from urllib.parse import quote
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from entro_sign import clock
from entro_sign.auth import (
    DB,
    Teacher,
    get_owned_checkpoint,
    get_owned_course,
    get_owned_lesson,
    get_owned_request,
    require_teacher,
)
from entro_sign.models import (
    AttendanceOverride,
    Checkpoint,
    CheckpointKind,
    Course,
    Enrollment,
    FaceProfile,
    Lesson,
    LessonStatus,
    Record,
    Request,
    RequestKind,
    RequestStatus,
    User,
)
from entro_sign.schemas import (
    CheckpointCell,
    CheckpointOut,
    CourseBrief,
    CourseDetail,
    CourseIn,
    CourseOut,
    CourseStudent,
    LessonDetail,
    LessonSummary,
    OpenCheckpointIn,
    OverrideIn,
    OverrideOut,
    QrOut,
    RecordBrief,
    RequestOut,
    RequestStudent,
    ReviewIn,
    RosterRow,
    StartLessonIn,
    StatusCounts,
    StudentBrief,
)
from entro_sign.services.attendance import (
    StudentLessonResult,
    compute_lesson,
    lesson_date,
)
from entro_sign.services.seal import make_seal
from entro_sign.settings import get_settings

router = APIRouter(prefix="/teacher", dependencies=[Depends(require_teacher)])
INVITE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def checkpoint_out(cp: Checkpoint, now: datetime) -> CheckpointOut:
    return CheckpointOut(
        id=cp.id,
        kind=cp.kind,
        opened_at=cp.opened_at,
        closes_at=cp.closes_at,
        is_open=cp.opened_at <= now < cp.closes_at,
    )


def cells_out(result: StudentLessonResult) -> list[CheckpointCell]:
    return [
        CheckpointCell(
            checkpoint_id=cp.id,
            status=status,
            record=RecordBrief.model_validate(record) if record is not None else None,
        )
        for cp, status, record in result.cells
    ]


async def request_out(db: AsyncSession, req: Request) -> RequestOut:
    student = await db.get(User, req.student_id)
    record = await db.get(Record, req.record_id) if req.record_id is not None else None
    cp = await db.get(Checkpoint, record.checkpoint_id) if record is not None else None
    lesson = await db.get(Lesson, cp.lesson_id) if cp is not None else None
    course = await db.get(Course, lesson.course_id if lesson is not None else req.course_id)
    return RequestOut(
        id=req.id,
        kind=req.kind,
        status=req.status,
        reason=req.reason,
        upload_id=req.upload_id,
        created_at=req.created_at,
        reviewed_at=req.reviewed_at,
        review_note=req.review_note,
        student=RequestStudent.model_validate(student),
        course=CourseBrief.model_validate(course),
        date=req.date,
        record=RecordBrief.model_validate(record) if record is not None else None,
        lesson_id=lesson.id if lesson is not None else None,
        checkpoint_kind=cp.kind if cp is not None else None,
    )


def _invite_code() -> str:
    return "".join(secrets.choice(INVITE_ALPHABET) for _ in range(8))


def _invite_conflict(exc: IntegrityError) -> bool:
    return "UNIQUE constraint failed: courses.invite_code" in str(exc.orig)


async def _course_out(db: AsyncSession, course: Course) -> CourseOut:
    student_count = await db.scalar(select(func.count()).select_from(Enrollment).where(Enrollment.course_id == course.id))
    active_id = await db.scalar(select(Lesson.id).where(Lesson.course_id == course.id, Lesson.ended_at.is_(None)))
    return CourseOut(
        id=course.id, name=course.name, invite_code=course.invite_code,
        student_count=student_count or 0, active_lesson_id=active_id,
    )


async def _enrollment(db: AsyncSession, course_id: int, student_id: int) -> Enrollment:
    enrollment = await db.get(Enrollment, (course_id, student_id))
    if enrollment is None:
        raise HTTPException(404, "学生不存在")
    return enrollment


async def _students(db: AsyncSession, course_id: int) -> list[StudentBrief]:
    rows = (await db.execute(
        select(User, FaceProfile.user_id).join(Enrollment, Enrollment.student_id == User.id)
        .outerjoin(FaceProfile, FaceProfile.user_id == User.id)
        .where(Enrollment.course_id == course_id).order_by(User.student_no, User.id)
    )).all()
    return [
        StudentBrief(id=user.id, display_name=user.display_name, student_no=user.student_no, face_enrolled=profile_id is not None)
        for user, profile_id in rows
    ]


async def _lesson_detail(db: AsyncSession, lesson: Lesson, now: datetime) -> LessonDetail:
    course = await db.get(Course, lesson.course_id)
    students = await _students(db, lesson.course_id)
    results = await compute_lesson(db, lesson, (student.id for student in students), now)
    checkpoints = (await db.scalars(
        select(Checkpoint).where(Checkpoint.lesson_id == lesson.id).order_by(Checkpoint.opened_at, Checkpoint.id)
    )).all()
    record_ids = select(Record.id).join(Checkpoint).where(Checkpoint.lesson_id == lesson.id)
    day = lesson_date(lesson)
    pending = await db.scalar(select(func.count()).select_from(Request).where(
        Request.status == RequestStatus.pending,
        or_(
            Request.record_id.in_(record_ids),
            (Request.kind == RequestKind.leave) & (Request.course_id == lesson.course_id) & (Request.date == day),
        ),
    ))
    return LessonDetail(
        id=lesson.id,
        course=CourseBrief.model_validate(course),
        started_at=lesson.started_at,
        ended_at=lesson.ended_at,
        lat=lesson.lat,
        lng=lesson.lng,
        radius_m=lesson.radius_m,
        checkpoints=[checkpoint_out(cp, now) for cp in checkpoints],
        roster=[
            RosterRow(
                student=student,
                status=results[student.id].status,
                override=OverrideOut.model_validate(results[student.id].override) if results[student.id].override is not None else None,
                checkpoints=cells_out(results[student.id]),
            )
            for student in students
        ],
        pending_requests=pending or 0,
    )


@router.get("/courses", response_model=list[CourseOut])
async def teacher_list_courses(db: DB, teacher: Teacher) -> list[CourseOut]:
    courses = (await db.scalars(select(Course).where(Course.teacher_id == teacher.id).order_by(Course.created_at.desc(), Course.id.desc()))).all()
    counts = dict((await db.execute(
        select(Enrollment.course_id, func.count()).join(Course).where(Course.teacher_id == teacher.id).group_by(Enrollment.course_id)
    )).all())
    active = dict((await db.execute(
        select(Lesson.course_id, Lesson.id).join(Course).where(Course.teacher_id == teacher.id, Lesson.ended_at.is_(None))
    )).all())
    return [CourseOut(id=course.id, name=course.name, invite_code=course.invite_code,
                      student_count=counts.get(course.id, 0), active_lesson_id=active.get(course.id)) for course in courses]


@router.post("/courses", response_model=CourseOut)
async def teacher_create_course(body: CourseIn, db: DB, teacher: Teacher) -> CourseOut:
    now = clock.now()
    while True:
        try:
            async with db.begin_nested():
                course = Course(teacher_id=teacher.id, name=body.name, invite_code=_invite_code(), created_at=now)
                db.add(course)
                await db.flush()
            break
        except IntegrityError as exc:
            if not _invite_conflict(exc):
                raise
    await db.commit()
    return await _course_out(db, course)


async def _course_results(db: AsyncSession, course_id: int, student_ids: Sequence[int], now: datetime) -> list[tuple[Lesson, dict[int, StudentLessonResult]]]:
    """Every lesson of the course, newest first, with each listed student's result."""
    lessons = (await db.scalars(select(Lesson).where(Lesson.course_id == course_id).order_by(Lesson.started_at.desc(), Lesson.id.desc()))).all()
    return [(lesson, await compute_lesson(db, lesson, student_ids, now)) for lesson in lessons]


@router.get("/courses/{course_id}", response_model=CourseDetail)
async def teacher_get_course(course_id: int, db: DB, teacher: Teacher) -> CourseDetail:
    course = await get_owned_course(db, course_id, teacher)
    students = await _students(db, course.id)
    stats = {student.id: StatusCounts() for student in students}
    summaries = []
    for lesson, results in await _course_results(db, course.id, [student.id for student in students], clock.now()):
        counts = StatusCounts()
        for student_id, result in results.items():
            setattr(counts, result.status.value, getattr(counts, result.status.value) + 1)
            student_stats = stats[student_id]
            setattr(student_stats, result.status.value, getattr(student_stats, result.status.value) + 1)
        summaries.append(LessonSummary(id=lesson.id, started_at=lesson.started_at, ended_at=lesson.ended_at, counts=counts))
    return CourseDetail(
        **(await _course_out(db, course)).model_dump(),
        students=[CourseStudent(**student.model_dump(), stats=stats[student.id]) for student in students],
        lessons=summaries,
    )


# Same words as lessonStatusLabel in src/lib/labels.ts.
STATUS_LABEL = {
    LessonStatus.present: "出勤",
    LessonStatus.late: "迟到",
    LessonStatus.leave: "请假",
    LessonStatus.absent: "缺勤",
    LessonStatus.pending: "待定",
}


def _cell(text: str) -> str:
    # Spreadsheet formulas can be embedded in student-provided text.
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@router.get("/courses/{course_id}/attendance.csv", response_class=Response,
            responses={200: {"content": {"text/csv": {"schema": {"type": "string"}}}, "description": "CSV"}})
async def teacher_export_attendance(course_id: int, db: DB, teacher: Teacher) -> Response:
    course = await get_owned_course(db, course_id, teacher)
    students = await _students(db, course.id)
    results = await _course_results(db, course.id, [student.id for student in students], clock.now())
    results.reverse()
    zone = ZoneInfo(get_settings().timezone)
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["学号", "姓名", *(lesson.started_at.astimezone(zone).strftime("%m-%d %H:%M") for lesson, _ in results), *STATUS_LABEL.values()])
    for student in students:
        statuses = [lesson_results[student.id].status for _, lesson_results in results]
        writer.writerow([_cell(student.student_no or ""), _cell(student.display_name), *(STATUS_LABEL[status] for status in statuses),
                         *(statuses.count(status) for status in STATUS_LABEL)])
    return Response(
        content=("\ufeff" + buffer.getvalue()).encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=\"attendance.csv\"; filename*=UTF-8''{quote(course.name + '-考勤.csv')}"},
    )


@router.patch("/courses/{course_id}", response_model=CourseOut)
async def teacher_rename_course(course_id: int, body: CourseIn, db: DB, teacher: Teacher) -> CourseOut:
    course = await get_owned_course(db, course_id, teacher)
    course.name = body.name
    await db.commit()
    return await _course_out(db, course)


@router.delete("/courses/{course_id}", status_code=204, response_class=Response)
async def teacher_delete_course(course_id: int, db: DB, teacher: Teacher) -> Response:
    course = await get_owned_course(db, course_id, teacher)
    await db.execute(delete(Course).where(Course.id == course.id))
    await db.commit()
    return Response(status_code=204)


@router.post("/courses/{course_id}/invite-code", response_model=CourseOut)
async def teacher_reset_invite(course_id: int, db: DB, teacher: Teacher) -> CourseOut:
    course = await get_owned_course(db, course_id, teacher)
    while True:
        code = _invite_code()
        if code == course.invite_code:
            continue
        try:
            async with db.begin_nested():
                await db.execute(update(Course).where(Course.id == course.id).values(invite_code=code).execution_options(synchronize_session=False))
            break
        except IntegrityError as exc:
            if not _invite_conflict(exc):
                raise
    await db.refresh(course)
    await db.commit()
    return await _course_out(db, course)


@router.delete("/courses/{course_id}/students/{student_id}", status_code=204, response_class=Response)
async def teacher_remove_student(course_id: int, student_id: int, db: DB, teacher: Teacher) -> Response:
    await get_owned_course(db, course_id, teacher)
    enrollment = await _enrollment(db, course_id, student_id)
    await db.delete(enrollment)
    await db.commit()
    return Response(status_code=204)


@router.delete("/courses/{course_id}/students/{student_id}/face", status_code=204, response_class=Response)
async def teacher_reset_face(course_id: int, student_id: int, db: DB, teacher: Teacher) -> Response:
    await get_owned_course(db, course_id, teacher)
    await _enrollment(db, course_id, student_id)
    await db.execute(delete(FaceProfile).where(FaceProfile.user_id == student_id))
    await db.commit()
    return Response(status_code=204)


@router.post("/courses/{course_id}/lessons", response_model=LessonDetail)
async def teacher_start_lesson(course_id: int, body: StartLessonIn, db: DB, teacher: Teacher) -> LessonDetail:
    course = await get_owned_course(db, course_id, teacher)
    if await db.scalar(select(Lesson.id).where(Lesson.course_id == course.id, Lesson.ended_at.is_(None))) is not None:
        raise HTTPException(409, "这门课正在上课")
    now = clock.now()
    lesson = Lesson(course_id=course.id, started_at=now, ended_at=None, lat=body.lat, lng=body.lng, radius_m=body.radius_m)
    db.add(lesson)
    await db.flush()
    db.add(Checkpoint(lesson_id=lesson.id, kind=CheckpointKind.checkin, opened_at=now,
                      closes_at=now + timedelta(seconds=body.duration_s), secret=os.urandom(32)))
    await db.commit()
    return await _lesson_detail(db, lesson, now)


@router.get("/lessons/{lesson_id}", response_model=LessonDetail)
async def teacher_get_lesson(lesson_id: int, db: DB, teacher: Teacher) -> LessonDetail:
    lesson = await get_owned_lesson(db, lesson_id, teacher)
    return await _lesson_detail(db, lesson, clock.now())


@router.post("/lessons/{lesson_id}/checkpoints", response_model=CheckpointOut)
async def teacher_open_checkpoint(lesson_id: int, body: OpenCheckpointIn, db: DB, teacher: Teacher) -> CheckpointOut:
    lesson = await get_owned_lesson(db, lesson_id, teacher)
    if lesson.ended_at is not None:
        raise HTTPException(409, "课堂已结束")
    now = clock.now()
    if await db.scalar(select(Checkpoint.id).where(Checkpoint.lesson_id == lesson.id, Checkpoint.closes_at > now)) is not None:
        raise HTTPException(409, "还有正在放映的二维码")
    if await db.scalar(select(Checkpoint.id).where(Checkpoint.lesson_id == lesson.id, Checkpoint.kind == CheckpointKind.checkout)) is not None:
        raise HTTPException(409, "已经发起过签退" if body.kind == "checkout" else "签退后不能再续签")
    cp = Checkpoint(lesson_id=lesson.id, kind=CheckpointKind(body.kind), opened_at=now,
                    closes_at=now + timedelta(seconds=body.duration_s), secret=os.urandom(32))
    db.add(cp)
    await db.commit()
    return checkpoint_out(cp, now)


@router.post("/checkpoints/{checkpoint_id}/close", response_model=CheckpointOut)
async def teacher_close_checkpoint(checkpoint_id: int, db: DB, teacher: Teacher) -> CheckpointOut:
    cp = await get_owned_checkpoint(db, checkpoint_id, teacher)
    now = clock.now()
    cp.closes_at = min(cp.closes_at, now)
    await db.commit()
    return checkpoint_out(cp, now)


@router.get("/checkpoints/{checkpoint_id}/qr", response_model=QrOut)
async def teacher_checkpoint_qr(checkpoint_id: int, db: DB, teacher: Teacher) -> QrOut:
    cp = await get_owned_checkpoint(db, checkpoint_id, teacher)
    now = clock.now()
    if now > cp.closes_at:
        raise HTTPException(409, "放映已结束")
    token, seed, refresh_in_ms = make_seal(cp, now)
    return QrOut(token=token, seed=seed.hex(), refresh_in_ms=refresh_in_ms, closes_at=cp.closes_at)


@router.post("/lessons/{lesson_id}/end", response_model=LessonDetail)
async def teacher_end_lesson(lesson_id: int, db: DB, teacher: Teacher) -> LessonDetail:
    lesson = await get_owned_lesson(db, lesson_id, teacher)
    if lesson.ended_at is not None:
        raise HTTPException(409, "课堂已结束")
    now = clock.now()
    lesson.ended_at = now
    await db.execute(update(Checkpoint).where(Checkpoint.lesson_id == lesson.id, Checkpoint.closes_at > now).values(closes_at=now))
    await db.commit()
    return await _lesson_detail(db, lesson, now)


@router.put("/lessons/{lesson_id}/students/{student_id}/override", response_model=OverrideOut)
async def teacher_set_override(lesson_id: int, student_id: int, body: OverrideIn, db: DB, teacher: Teacher) -> OverrideOut:
    lesson = await get_owned_lesson(db, lesson_id, teacher)
    await _enrollment(db, lesson.course_id, student_id)
    override = await db.get(AttendanceOverride, (lesson.id, student_id))
    if override is None:
        override = AttendanceOverride(lesson_id=lesson.id, student_id=student_id)
        db.add(override)
    override.status = LessonStatus(body.status)
    override.note = body.note
    override.teacher_id = teacher.id
    override.updated_at = clock.now()
    await db.commit()
    return OverrideOut.model_validate(override)


@router.delete("/lessons/{lesson_id}/students/{student_id}/override", status_code=204, response_class=Response)
async def teacher_clear_override(lesson_id: int, student_id: int, db: DB, teacher: Teacher) -> Response:
    lesson = await get_owned_lesson(db, lesson_id, teacher)
    await _enrollment(db, lesson.course_id, student_id)
    await db.execute(delete(AttendanceOverride).where(AttendanceOverride.lesson_id == lesson.id, AttendanceOverride.student_id == student_id))
    await db.commit()
    return Response(status_code=204)


@router.get("/requests", response_model=list[RequestOut])
async def teacher_list_requests(db: DB, teacher: Teacher, status: RequestStatus | None = None) -> list[RequestOut]:
    course_ids = select(Course.id).where(Course.teacher_id == teacher.id)
    record_ids = select(Record.id).join(Checkpoint).join(Lesson).join(Course).where(Course.teacher_id == teacher.id)
    statement = select(Request).where(or_(
        (Request.kind == RequestKind.leave) & Request.course_id.in_(course_ids),
        Request.record_id.in_(record_ids),
    ))
    if status is not None:
        statement = statement.where(Request.status == status)
    requests = (await db.scalars(statement.order_by(Request.created_at.desc(), Request.id.desc()))).all()
    return [await request_out(db, req) for req in requests]


@router.post("/requests/{request_id}/review", response_model=RequestOut)
async def teacher_review_request(request_id: int, body: ReviewIn, db: DB, teacher: Teacher) -> RequestOut:
    req = await get_owned_request(db, request_id, teacher)
    if req.status != RequestStatus.pending:
        raise HTTPException(409, "申请已处理")
    req.status = RequestStatus.approved if body.approve else RequestStatus.rejected
    req.reviewer_id = teacher.id
    req.reviewed_at = clock.now()
    req.review_note = body.note
    await db.commit()
    return await request_out(db, req)
