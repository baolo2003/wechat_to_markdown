from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(slots=True)
class Settings:
    output_dir: Path
    user_agent: str
    cookie: str
    feishu_app_id: str
    feishu_app_secret: str
    feishu_folder_token: str
    timeout_seconds: int = 20


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/136.0.0.0 Safari/537.36"
)


def load_settings() -> Settings:
    load_dotenv()
    output_dir = Path(os.getenv("OUTPUT_DIR", "output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "images").mkdir(parents=True, exist_ok=True)

    return Settings(
        output_dir=output_dir,
        user_agent=os.getenv("WECHAT_USER_AGENT", DEFAULT_USER_AGENT),
        cookie=os.getenv("WECHAT_COOKIE", ""),
        feishu_app_id=os.getenv("FEISHU_APP_ID", ""),
        feishu_app_secret=os.getenv("FEISHU_APP_SECRET", ""),
        feishu_folder_token=os.getenv("FEISHU_FOLDER_TOKEN", ""),
    )
