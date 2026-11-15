from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, FastAPI
from starlette.exceptions import HTTPException
from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from entro_sign import db
from entro_sign.routers import auth, files, student, teacher
from entro_sign.settings import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    for directory in (settings.data_dir, settings.data_dir / "uploads", settings.data_dir / "models"):
        directory.mkdir(parents=True, exist_ok=True)
    db.init_engine(settings)
    await db.create_all()
    try:
        yield
    finally:
        await db.engine.dispose()


class SPAStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope: Scope) -> Response:
        try:
            response = await super().get_response(path, scope)
        except HTTPException as exc:
            if exc.status_code != 404:
                raise
        else:
            if response.status_code != 404:
                return response
        return await super().get_response("index.html", scope)


app = FastAPI(title="EntroSign", lifespan=lifespan, generate_unique_id_function=lambda route: route.name)
api_router = APIRouter(prefix="/api")
for router in (auth.router, files.router, teacher.router, student.router):
    api_router.include_router(router)
app.include_router(api_router)
if Path("build/index.html").is_file():
    app.mount("/", SPAStaticFiles(directory="build", html=True), name="spa")
