from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ENTRO_SIGN_")

    data_dir: Path = Path("data")
    teacher_code: str = ""
    timezone: str = "Asia/Shanghai"
    cookie_secure: bool = False
    session_ttl_days: int = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()
