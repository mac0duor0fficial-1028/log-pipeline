import os
from pathlib import Path
from dotenv import load_dotenv

# Resolve project root (/log-pipeline) and load .env if it exists
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    DB_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    DB_PORT: int = int(os.getenv("POSTGRES_PORT", "5432"))
    DB_NAME: str = os.getenv("POSTGRES_DB", "logs_db")
    DB_USER: str = os.getenv("POSTGRES_USER", "postgres")
    DB_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")

    # Resolve log path relative to project root if a relative path is given
    _raw_log_path = os.getenv("LOG_FILE_PATH", "logs/access.log")
    LOG_FILE_PATH: Path = (
        Path(_raw_log_path)
        if Path(_raw_log_path).is_absolute()
        else BASE_DIR / _raw_log_path
    )

    @classmethod
    def db_params(cls) -> dict:
        return {
            "host": cls.DB_HOST,
            "port": cls.DB_PORT,
            "dbname": cls.DB_NAME,
            "user": cls.DB_USER,
            "password": cls.DB_PASSWORD,
        }
