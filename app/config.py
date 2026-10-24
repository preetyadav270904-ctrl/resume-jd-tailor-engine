import os
import sys
import logging
from dotenv import load_dotenv

load_dotenv()

# Setup root application logger
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger("resumematch")


class Settings:
    def __init__(self):
        self.app_name: str = "ResumeMatch API"
        self.env: str = os.getenv("APP_ENV", "development")
        self.groq_api_key: str = os.getenv("GROQ_API_KEY", "").strip()
        self.model_name: str = "qwen/qwen3.8-27b"
        self.max_pdf_size_mb: int = 5

    def check_credentials(self) -> None:
        if not self.groq_api_key or self.groq_api_key.startswith("your_"):
            logger.error("Missing GROQ_API_KEY in environment variables.")
            raise RuntimeError("GROQ_API_KEY is not configured. Add it to your .env file.")


settings = Settings()