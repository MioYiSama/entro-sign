from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from entro_sign.constants import FACTOR_WINDOW, LATE_WINDOW, QR_GRACE_S
from entro_sign.models import (
    AttendanceOverride,
    Checkpoint,
    CheckpointKind,
    CheckpointStatus,
    Lesson,
    LessonStatus,
    Record,
    Request,
    RequestKind,
    RequestStatus,
)
from entro_sign.settings import get_settings


@dataclass
class StudentLessonResult:
    status: LessonStatus
    cells: list[tuple[Checkpoint, CheckpointStatus, Record | None]]
    override: AttendanceOverride | None


LIVE_LEAVE = (RequestStatus.pending, RequestStatus.approved)


def lesson_date(lesson: Lesson) -> date:
    """The local calendar day a lesson belongs to; leave is requested per course and day."""
    return lesson.started_at.astimezone(ZoneInfo(get_settings().timezone)).date()


async def has_leave(db: AsyncSession, student_id: int, course_id: int, day: date) -> bool:
    """A pending or approved leave exempts the student from every check-in that day."""
    return await db.scalar(select(Request.id).where(
        Request.student_id == student_id, Request.course_id == course_id,
        Request.kind == RequestKind.leave, Request.date == day,
        Request.status.in_(LIVE_LEAVE),
    ).limit(1)) is not None


def checkpoint_status(
    cp: Checkpoint,
    lesson: Lesson,
    record: Record | None,
    requests_of_record: Sequence[Request],
    now: datetime,
) -> CheckpointStatus:
    if record is None:
        if now <= cp.closes_at + timedelta(seconds=QR_GRACE_S):
            return CheckpointStatus.pending
        if (
            cp.kind == CheckpointKind.checkin
            and lesson.ended_at is None
            and now <= cp.opened_at + LATE_WINDOW
        ):
            return CheckpointStatus.pending
        return CheckpointStatus.failed

    if record.late:
        request = next((req for req in requests_of_record if req.kind == RequestKind.late), None)
        if request is not None:
            return {
                RequestStatus.approved: CheckpointStatus.late,
                RequestStatus.rejected: CheckpointStatus.failed,
                RequestStatus.pending: CheckpointStatus.pending,
            }[request.status]
        return (
            CheckpointStatus.pending
            if now <= record.created_at + FACTOR_WINDOW
            else CheckpointStatus.failed
        )

    if (record.face_ok is None or record.location_ok is None) and now <= record.created_at + FACTOR_WINDOW:
        return CheckpointStatus.pending
    face_ok = record.face_ok is True
    location_ok = record.location_ok is True
    if face_ok and location_ok:
        return CheckpointStatus.success
    if not face_ok and not location_ok:
        return CheckpointStatus.failed
    kind = RequestKind.location if face_ok else RequestKind.face
    request = next((req for req in requests_of_record if req.kind == kind), None)
    if request is None or request.status == RequestStatus.rejected:
        return CheckpointStatus.failed
    return CheckpointStatus.success if request.status == RequestStatus.approved else CheckpointStatus.pending


def lesson_status(
    lesson: Lesson,
    checkpoint_statuses: Iterable[CheckpointStatus],
    leave_requests: Iterable[Request],
    override: AttendanceOverride | None,
) -> LessonStatus:
    if override is not None:
        return override.status
    day = lesson_date(lesson)
    leave_statuses = {
        req.status
        for req in leave_requests
        if req.kind == RequestKind.leave and req.course_id == lesson.course_id and req.date == day
    }
    if RequestStatus.approved in leave_statuses:
        return LessonStatus.leave
    # Missed check-ins don't count while the leave awaits review.
    if RequestStatus.pending in leave_statuses:
        return LessonStatus.pending
    statuses = set(checkpoint_statuses)
    if CheckpointStatus.failed in statuses:
        return LessonStatus.absent
    if CheckpointStatus.pending in statuses:
        return LessonStatus.pending
    if CheckpointStatus.late in statuses:
        return LessonStatus.late
    return LessonStatus.present


async def compute_lesson(
    db: AsyncSession,
    lesson: Lesson,
    student_ids: Iterable[int],
    now: datetime,
) -> dict[int, StudentLessonResult]:
    student_ids = tuple(student_ids)
    if not student_ids:
        return {}
    checkpoints = (await db.scalars(
        select(Checkpoint).where(Checkpoint.lesson_id == lesson.id).order_by(Checkpoint.opened_at, Checkpoint.id)
    )).all()
    records = (await db.scalars(
        select(Record).join(Checkpoint).where(
            Checkpoint.lesson_id == lesson.id, Record.student_id.in_(student_ids)
        )
    )).all()
    requests = (await db.scalars(
        select(Request).join(Record, Request.record_id == Record.id).join(Checkpoint).where(
            Checkpoint.lesson_id == lesson.id, Record.student_id.in_(student_ids)
        )
    )).all()
    overrides = (await db.scalars(
        select(AttendanceOverride).where(
            AttendanceOverride.lesson_id == lesson.id,
            AttendanceOverride.student_id.in_(student_ids),
        )
    )).all()
    leaves = (await db.scalars(
        select(Request).where(
            Request.kind == RequestKind.leave,
            Request.course_id == lesson.course_id,
            Request.date == lesson_date(lesson),
            Request.student_id.in_(student_ids),
        )
    )).all()
    record_map = {(record.student_id, record.checkpoint_id): record for record in records}
    requests_by_record = defaultdict(list)
    for request in requests:
        requests_by_record[request.record_id].append(request)
    leaves_by_student = defaultdict(list)
    for request in leaves:
        leaves_by_student[request.student_id].append(request)
    overrides_by_student = {override.student_id: override for override in overrides}
    results = {}
    for student_id in student_ids:
        cells = []
        for cp in checkpoints:
            record = record_map.get((student_id, cp.id))
            status = checkpoint_status(
                cp, lesson, record, requests_by_record.get(record.id, ()) if record is not None else (), now
            )
            cells.append((cp, status, record))
        override = overrides_by_student.get(student_id)
        results[student_id] = StudentLessonResult(
            status=lesson_status(
                lesson, (status for _, status, _ in cells), leaves_by_student.get(student_id, ()), override
            ),
            cells=cells,
            override=override,
        )
    return results
