from datetime import date as Date
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from entro_sign.models import (
    CheckpointKind,
    CheckpointStatus,
    LessonStatus,
    RequestKind,
    RequestStatus,
    Role,
)


class Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class RegisterIn(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,32}$")
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=32)
    role: Role
    student_no: str | None = Field(default=None, pattern=r"^[A-Za-z0-9]{1,32}$")
    teacher_code: str | None = None

    @model_validator(mode="after")
    def require_student_no(self):
        if self.role == Role.student and not self.student_no:
            raise ValueError("学生必须填写学号")
        return self


class LoginIn(BaseModel):
    username: str
    password: str


class UserOut(Out):
    id: int
    username: str
    display_name: str
    role: Role
    student_no: str | None
    face_enrolled: bool


class CourseIn(BaseModel):
    name: str = Field(min_length=1, max_length=64)


class CourseOut(Out):
    id: int
    name: str
    invite_code: str
    student_count: int
    active_lesson_id: int | None


class StatusCounts(BaseModel):
    present: int = 0
    late: int = 0
    leave: int = 0
    absent: int = 0
    pending: int = 0


class StudentBrief(Out):
    id: int
    display_name: str
    student_no: str | None
    face_enrolled: bool


class CourseStudent(StudentBrief):
    stats: StatusCounts


class LessonSummary(Out):
    id: int
    started_at: datetime
    ended_at: datetime | None
    counts: StatusCounts


class CourseDetail(CourseOut):
    students: list[CourseStudent]
    lessons: list[LessonSummary]


class CourseBrief(Out):
    id: int
    name: str


class CheckpointOut(Out):
    id: int
    kind: CheckpointKind
    opened_at: datetime
    closes_at: datetime
    is_open: bool


class RecordBrief(Out):
    id: int
    late: bool
    face_ok: bool | None
    location_ok: bool | None
    distance_m: float | None
    face_upload_id: str | None


class CheckpointCell(BaseModel):
    checkpoint_id: int
    status: CheckpointStatus
    record: RecordBrief | None


class OverrideOut(Out):
    status: LessonStatus
    note: str
    teacher_id: int
    updated_at: datetime


class RosterRow(BaseModel):
    student: StudentBrief
    status: LessonStatus
    override: OverrideOut | None
    checkpoints: list[CheckpointCell]


class LessonDetail(Out):
    id: int
    course: CourseBrief
    started_at: datetime
    ended_at: datetime | None
    lat: float
    lng: float
    radius_m: int
    checkpoints: list[CheckpointOut]
    roster: list[RosterRow]
    pending_requests: int


class StartLessonIn(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    radius_m: int = Field(ge=20, le=1000)
    duration_s: int = Field(ge=30, le=1800)


class OpenCheckpointIn(BaseModel):
    kind: Literal["recheck", "checkout"]
    duration_s: int = Field(ge=30, le=1800)


class OverrideIn(BaseModel):
    status: Literal["present", "late", "leave", "absent"]
    note: str


class QrOut(BaseModel):
    token: str
    seed: str
    refresh_in_ms: int
    closes_at: datetime


class UploadOut(BaseModel):
    id: str


class ChallengeOut(Out):
    id: str
    steps: list[str]
    expires_at: datetime


class RequestBrief(Out):
    id: int
    kind: RequestKind
    status: RequestStatus


class RecordOut(Out):
    id: int
    checkpoint: CheckpointOut
    lesson_id: int
    course_name: str
    created_at: datetime
    deadline: datetime
    late: bool
    face_ok: bool | None
    face_attempts: int
    location_ok: bool | None
    location_attempts: int
    distance_m: float | None
    status: CheckpointStatus
    requests: list[RequestBrief]


class ActiveLesson(Out):
    lesson_id: int
    started_at: datetime
    open_checkpoint: CheckpointOut | None
    late_checkpoint_id: int | None
    late_until: datetime | None
    on_leave: bool
    records: list[RecordOut]


class StudentCourse(Out):
    id: int
    name: str
    teacher_name: str
    active: ActiveLesson | None


class StudentLessonRow(Out):
    lesson_id: int
    started_at: datetime
    ended_at: datetime | None
    status: LessonStatus
    checkpoints: list[CheckpointCell]


class StudentCourseDetail(Out):
    id: int
    name: str
    teacher_name: str
    lessons: list[StudentLessonRow]


class JoinIn(BaseModel):
    invite_code: str


class LocationIn(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    accuracy: float = Field(ge=0)


class AppealIn(BaseModel):
    kind: Literal["face", "location"]
    reason: str = Field(min_length=1, max_length=500)
    upload_id: str | None = None


class LeaveIn(BaseModel):
    course_id: int
    date: Date
    reason: str = Field(min_length=1, max_length=500)
    upload_id: str


class ReviewIn(BaseModel):
    approve: bool
    note: str | None = None


class RequestStudent(Out):
    id: int
    display_name: str
    student_no: str | None


class RequestOut(Out):
    id: int
    kind: RequestKind
    status: RequestStatus
    reason: str
    upload_id: str | None
    created_at: datetime
    reviewed_at: datetime | None
    review_note: str | None
    student: RequestStudent
    course: CourseBrief
    date: Date | None
    record: RecordBrief | None
    lesson_id: int | None
    checkpoint_kind: CheckpointKind | None


class AttemptResult(BaseModel):
    record: RecordOut
    ok: bool
    message: str | None

