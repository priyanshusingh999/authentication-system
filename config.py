import os
import secrets


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    MONGO_URI = os.environ.get("MONGO_URI", "")
    MONGO_DBNAME = os.environ.get("MONGO_DBNAME", "")
    MAIL_SERVER = os.getenv("MAIL_SERVER", "")
    MAIL_PORT = int(os.getenv("MAIL_PORT", ""))
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
    PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "")
