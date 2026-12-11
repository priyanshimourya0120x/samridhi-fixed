import os
from pathlib import Path
from dotenv import load_dotenv

# Load local .env values before reading configuration.
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
ON_VERCEL = os.getenv("VERCEL", "").lower() == "1"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-development-only-change-before-deploy")

    # Vercel's deployed filesystem is read-only except for /tmp. Use /tmp for
    # a temporary fallback database; configure DATABASE_URL for persistent data.
    if ON_VERCEL:
        DEFAULT_DATABASE_URL = "sqlite:////tmp/samreddhe.db"
    else:
        DEFAULT_DATABASE_URL = f"sqlite:///{BASE_DIR / 'instance' / 'samreddhe.db'}"

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    # Some providers supply mysql://; SQLAlchemy should use the installed PyMySQL driver.
    if SQLALCHEMY_DATABASE_URI.startswith("mysql://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace(
            "mysql://", "mysql+pymysql://", 1
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "ChangeMe123!")
