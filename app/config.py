import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "change_me_dev_only")
JWT_ALG = "HS256"
JWT_EXPIRE = timedelta(hours=2)

TWO_FA_CODE_EXPIRE_MINUTES = int(os.getenv("TWO_FA_CODE_EXPIRE_MINUTES", "10"))
TWO_FA_RATE_LIMIT_PER_MINUTE = int(os.getenv("TWO_FA_RATE_LIMIT_PER_MINUTE", "3"))

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587") or 587)
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
SMTP_FROM = os.getenv("SMTP_FROM", "noreply@example.com")
ALLOW_CONSOLE_EMAIL_FALLBACK = os.getenv("ALLOW_CONSOLE_EMAIL_FALLBACK", "true").lower() == "true"

MAX_DOC_TEXT_CHARS = int(os.getenv("MAX_DOC_TEXT_CHARS", "15000"))

