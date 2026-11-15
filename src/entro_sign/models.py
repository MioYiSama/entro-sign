from datetime import date as Date
from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    JSON,
    Boolean,
    Enum,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    UniqueConstraint,
)
from sqlalchemy import Date as SQLDate
from sqlalchemy.orm import Mapped, mapped_column

from entro_sign.db import Base, UTCDateTime


class Role(StrEnum):
    teacher = "teacher"
    student = "student"


class CheckpointKind(StrEnum):
    checkin = "checkin"
    recheck = "recheck"
    checkout = "checkout"


class RequestKind(StrEnum):
    face = "face"
    location = "location"
    late = "late"
    leave = "leave"


class RequestStatus(StrEnum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class LessonStatus(StrEnum):
    present = "present"
    late = "late"
    leave = "leave"
    absent = "absent"
    pending = "pending"


class CheckpointStatus(StrEnum):
    success = "success"
    late = "late"
    pending = "pending"
    failed = "failed"


def fk(target: str):
    return ForeignKey(target, ondelete="CASCADE")


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(32), unique=True)
    password_hash: Mapped[str]
    display_name: Mapped[str]
    role: Mapped[Role] = mapped_column(Enum(Role, native_enum=False))
    student_no: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(UTCDateTime)


class AuthSession(Base):
    __tablename__ = "auth_sessions"
    token_hash: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(fk("users.id"))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime)


class Upload(Base):
    __tablename__ = "uploads"
    id: Mapped[str] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(fk("users.id"))
    path: Mapped[str]
    content_type: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(UTCDateTime)


class FaceProfile(Base):
    __tablename__ = "face_profiles"
    user_id: Mapped[int] = mapped_column(fk("users.id"), primary_key=True)
    embedding: Mapped[bytes] = mapped_column(LargeBinary)
    upload_id: Mapped[str] = mapped_column(fk("uploads.id"))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime)


class FaceChallenge(Base):
    __tablename__ = "face_challenges"
    id: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(fk("users.id"))
    steps: Mapped[list[str]] = mapped_column(JSON)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime)
    used: Mapped[bool] = mapped_column(Boolean, default=False)


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(fk("users.id"))
    name: Mapped[str]
    invite_code: Mapped[str] = mapped_column(unique=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime)


class Enrollment(Base):
    __tablename__ = "enrollments"
    course_id: Mapped[int] = mapped_column(fk("courses.id"), primary_key=True)
    student_id: Mapped[int] = mapped_column(fk("users.id"), primary_key=True)
    joined_at: Mapped[datetime] = mapped_column(UTCDateTime)


class Lesson(Base):
    __tablename__ = "lessons"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(fk("courses.id"))
    started_at: Mapped[datetime] = mapped_column(UTCDateTime)
    ended_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    radius_m: Mapped[int] = mapped_column(Integer)


class Checkpoint(Base):
    __tablename__ = "checkpoints"
    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[int] = mapped_column(fk("lessons.id"))
    kind: Mapped[CheckpointKind] = mapped_column(Enum(CheckpointKind, native_enum=False))
    opened_at: Mapped[datetime] = mapped_column(UTCDateTime)
    closes_at: Mapped[datetime] = mapped_column(UTCDateTime)
    secret: Mapped[bytes] = mapped_column(LargeBinary)


class Record(Base):
    __tablename__ = "records"
    __table_args__ = (UniqueConstraint("checkpoint_id", "student_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    checkpoint_id: Mapped[int] = mapped_column(fk("checkpoints.id"))
    student_id: Mapped[int] = mapped_column(fk("users.id"))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime)
    late: Mapped[bool] = mapped_column(Boolean, default=False)
    face_ok: Mapped[bool | None] = mapped_column(Boolean)
    face_attempts: Mapped[int] = mapped_column(default=0)
    face_upload_id: Mapped[str | None] = mapped_column(fk("uploads.id"))
    location_ok: Mapped[bool | None] = mapped_column(Boolean)
    location_attempts: Mapped[int] = mapped_column(default=0)
    distance_m: Mapped[float | None] = mapped_column(Float)


class Request(Base):
    __tablename__ = "requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(fk("users.id"))
    kind: Mapped[RequestKind] = mapped_column(Enum(RequestKind, native_enum=False))
    status: Mapped[RequestStatus] = mapped_column(Enum(RequestStatus, native_enum=False))
    record_id: Mapped[int | None] = mapped_column(fk("records.id"))
    course_id: Mapped[int | None] = mapped_column(fk("courses.id"))
    date: Mapped[Date | None] = mapped_column(SQLDate)
    reason: Mapped[str]
    upload_id: Mapped[str | None] = mapped_column(fk("uploads.id"))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime)
    reviewer_id: Mapped[int | None] = mapped_column(fk("users.id"))
    reviewed_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    review_note: Mapped[str | None]


class AttendanceOverride(Base):
    __tablename__ = "attendance_overrides"
    lesson_id: Mapped[int] = mapped_column(fk("lessons.id"), primary_key=True)
    student_id: Mapped[int] = mapped_column(fk("users.id"), primary_key=True)
    status: Mapped[LessonStatus] = mapped_column(Enum(LessonStatus, native_enum=False))
    note: Mapped[str]
    teacher_id: Mapped[int] = mapped_column(fk("users.id"))
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime)
