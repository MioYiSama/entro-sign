import mimetypes
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from entro_sign import clock
from entro_sign.auth import DB, CurrentUser
from entro_sign.constants import MAX_UPLOAD_BYTES
from entro_sign.models import Course, Enrollment, Role, Upload
from entro_sign.schemas import UploadOut
from entro_sign.settings import get_settings

router = APIRouter(tags=["files"])


def validate_image(data: bytes, content_type: str) -> None:
    if not content_type.startswith("image/"):
        raise HTTPException(415, "只能上传图片")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "图片太大")


async def read_image(file: UploadFile) -> bytes:
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    validate_image(data, file.content_type or "")
    return data


async def save_upload(db: AsyncSession, owner_id: int, data: bytes, content_type: str) -> Upload:
    validate_image(data, content_type)
    upload_id = uuid4().hex
    extension = mimetypes.guess_extension(content_type) or ".img"
    path = f"{upload_id}{extension}"
    await run_in_threadpool((get_settings().data_dir / "uploads" / path).write_bytes, data)
    upload = Upload(id=upload_id, owner_id=owner_id, path=path, content_type=content_type, created_at=clock.now())
    db.add(upload)
    await db.flush()
    return upload


async def own_upload(db: AsyncSession, upload_id: str, user_id: int) -> Upload:
    upload = await db.get(Upload, upload_id)
    if upload is None or upload.owner_id != user_id:
        raise HTTPException(404, "文件不存在")
    return upload


@router.post("/uploads", response_model=UploadOut)
async def upload_image(db: DB, user: CurrentUser, file: Annotated[UploadFile, File()]) -> UploadOut:
    upload = await save_upload(db, user.id, await read_image(file), file.content_type or "")
    return UploadOut(id=upload.id)


@router.get("/files/{upload_id}", response_class=FileResponse)
async def get_file(upload_id: str, db: DB, user: CurrentUser) -> FileResponse:
    upload = await db.get(Upload, upload_id)
    allowed = upload is not None and upload.owner_id == user.id
    if upload is not None and user.role == Role.teacher and not allowed:
        allowed = await db.scalar(select(Enrollment.student_id).join(Course).where(
            Enrollment.student_id == upload.owner_id, Course.teacher_id == user.id).limit(1)) is not None
    if upload is None or not allowed:
        raise HTTPException(404, "文件不存在")
    path: Path = get_settings().data_dir / "uploads" / upload.path
    if not path.is_file():
        raise HTTPException(404, "文件不存在")
    return FileResponse(path, media_type=upload.content_type)
