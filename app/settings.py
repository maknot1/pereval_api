from __future__ import annotations

import os


class Settings:
    db_host: str = os.getenv("FSTR_DB_HOST", "localhost")
    db_port: int = int(os.getenv("FSTR_DB_PORT", "5432"))
    db_login: str = os.getenv("FSTR_DB_LOGIN", "postgres")
    db_pass: str = os.getenv("FSTR_DB_PASS", "postgres")
    db_name: str = os.getenv("FSTR_DB_NAME", "pereval")


settings = Settings()
