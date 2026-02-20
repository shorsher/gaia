from __future__ import annotations

import logging
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings

log = logging.getLogger(__name__)


def _parse_labels(v: str) -> list[str]:
    return [label.strip().lower() for label in v.split(",") if label.strip()]


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    anthropic_api_key: str
    github_webhook_secret: str = ""
    github_token: str

    trigger_labels: str = "claude,gaia,ai-fix"
    work_dir: Path = Path("/tmp/gaia")
    port: int = 8000
    log_level: str = "INFO"

    @property
    def trigger_label_list(self) -> list[str]:
        return _parse_labels(self.trigger_labels)

    def model_post_init(self, __context: object) -> None:
        self.work_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()  # type: ignore[call-arg]
