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
    # Kilobits of the code's noise field a scan must reproduce; see docs/SEAL.md.
    seal_min_kbits: float = 48.0
    # Keep each scan photo next to its calibration sample; see docs/SEAL.md.
    calibration_images: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
