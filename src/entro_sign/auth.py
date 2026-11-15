import secrets
from datetime import timedelta
from hashlib import sha256
from typing import Annotated

from fastapi import Depends, HTTPException, Response
from fastapi import Request as HTTPRequest
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from entro_sign import clock
from entro_sign.constants import SESSION_COOKIE
from entro_sign.db import get_db
from entro_sign.models import (
    AuthSession,
    Checkpoint,
    Course,
    FaceProfile,
    Lesson,
    Record,
    Request,
    Role,
    User,
)
from entro_sign.schemas import UserOut
from entro_sign.settings import get_settings

password_hash = PasswordHash.recommended()
DB = Annotated[AsyncSession, Depends(get_db)]


async def current_user(request: HTTPRequest, db: DB) -> User:
    token = request.cookies.get(SESSION_COOKIE)
    session = await db.get(AuthSession, sha256(token.encode()).hexdigest()) if token else None
    if session is None:
        raise HTTPException(401, "请先登录")
    if session.expires_at <= clock.now():
        await db.delete(session)
        await db.commit()
        raise HTTPException(401, "请先登录")
    user = await db.get(User, session.user_id)
    if user is None:
        raise HTTPException(401, "请先登录")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


async def require_teacher(user: CurrentUser) -> User:
    if user.role != Role.teacher:
        raise HTTPException(403, "没有权限")
    return user


async def require_student(user: CurrentUser) -> User:
    if user.role != Role.student:
        raise HTTPException(403, "没有权限")
    return user


Teacher = Annotated[User, Depends(require_teacher)]
Student = Annotated[User, Depends(require_student)]


async def user_out(db: AsyncSession, user: User) -> UserOut:
    return UserOut(id=user.id, username=user.username, display_name=user.display_name,
                   role=user.role, student_no=user.student_no,
                   face_enrolled=await db.get(FaceProfile, user.id) is not None)


async def create_session(db: AsyncSession, user: User, response: Response) -> None:
    settings = get_settings()
    token = secrets.token_urlsafe(32)
    now = clock.now()
    ttl = timedelta(days=settings.session_ttl_days)
    db.add(AuthSession(token_hash=sha256(token.encode()).hexdigest(), user_id=user.id,
                       created_at=now, expires_at=now + ttl))
    response.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax",
                        secure=settings.cookie_secure, max_age=int(ttl.total_seconds()), path="/")


async def get_owned_course(db: AsyncSession, course_id: int, teacher: User) -> Course:
    course = await db.get(Course, course_id)
    if course is None or course.teacher_id != teacher.id:
        raise HTTPException(404, "课程不存在")
    return course


async def get_owned_lesson(db: AsyncSession, lesson_id: int, teacher: User) -> Lesson:
    lesson = await db.scalar(select(Lesson).join(Course).where(Lesson.id == lesson_id, Course.teacher_id == teacher.id))
    if lesson is None:
        raise HTTPException(404, "课堂不存在")
    return lesson


async def get_owned_checkpoint(db: AsyncSession, checkpoint_id: int, teacher: User) -> Checkpoint:
    cp = await db.scalar(select(Checkpoint).join(Lesson).join(Course).where(
        Checkpoint.id == checkpoint_id, Course.teacher_id == teacher.id))
    if cp is None:
        raise HTTPException(404, "课堂不存在")
    return cp


async def get_owned_request(db: AsyncSession, request_id: int, teacher: User) -> Request:
    req = await db.get(Request, request_id)
    if req is not None:
        course_id = req.course_id
        if req.record_id is not None:
            course_id = await db.scalar(select(Lesson.course_id).join(Checkpoint).join(Record).where(Record.id == req.record_id))
        course = await db.get(Course, course_id) if course_id is not None else None
        if course is not None and course.teacher_id == teacher.id:
            return req
    raise HTTPException(404, "申请不存在")


async def get_own_record(db: AsyncSession, record_id: int, student: User) -> Record:
    record = await db.get(Record, record_id)
    if record is None or record.student_id != student.id:
        raise HTTPException(404, "记录不存在")
    return record
