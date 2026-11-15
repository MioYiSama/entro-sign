from hashlib import sha256

from fastapi import APIRouter, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from entro_sign import clock
from entro_sign.auth import DB, CurrentUser, create_session, password_hash, user_out
from entro_sign.constants import SESSION_COOKIE
from entro_sign.models import AuthSession, Role, User
from entro_sign.schemas import LoginIn, RegisterIn, UserOut
from entro_sign.settings import get_settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut)
async def auth_register(body: RegisterIn, db: DB, response: Response) -> UserOut:
    settings = get_settings()
    if body.role == Role.teacher and (not settings.teacher_code or body.teacher_code != settings.teacher_code):
        raise HTTPException(403, "教师注册码不正确")
    user = User(username=body.username, password_hash=password_hash.hash(body.password),
                display_name=body.display_name, role=body.role, student_no=body.student_no,
                created_at=clock.now())
    db.add(user)
    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(409, "用户名已被使用") from None
    await create_session(db, user, response)
    return await user_out(db, user)


@router.post("/login", response_model=UserOut)
async def auth_login(body: LoginIn, db: DB, response: Response) -> UserOut:
    user = await db.scalar(select(User).where(User.username == body.username))
    if user is None or not password_hash.verify(body.password, user.password_hash):
        raise HTTPException(401, "用户名或密码错误")
    await create_session(db, user, response)
    return await user_out(db, user)


@router.post("/logout", status_code=204)
async def auth_logout(request: Request, response: Response, db: DB) -> None:
    token = request.cookies.get(SESSION_COOKIE)
    session = await db.get(AuthSession, sha256(token.encode()).hexdigest()) if token else None
    if session is not None:
        await db.delete(session)
    response.delete_cookie(SESSION_COOKIE, path="/", secure=get_settings().cookie_secure,
                           httponly=True, samesite="lax")


@router.get("/me", response_model=UserOut)
async def auth_me(user: CurrentUser, db: DB) -> UserOut:
    return await user_out(db, user)
