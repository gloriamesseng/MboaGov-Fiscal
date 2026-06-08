import logging
import sys
from starlette.config import Config
from starlette.datastructures import Secret
import os
from core.settings import settings
config = Config(".env")

API_PREFIX = "/api"
VERSION = "0.1.0"
DEBUG: bool = config("DEBUG", cast=bool, default=False)
MAX_CONNECTIONS_COUNT: int = config("MAX_CONNECTIONS_COUNT", cast=int, default=10)
MIN_CONNECTIONS_COUNT: int = config("MIN_CONNECTIONS_COUNT", cast=int, default=10)
SECRET_KEY: Secret = config("SECRET_KEY", cast=Secret, default="")
MEMOIZATION_FLAG: bool = config("MEMOIZATION_FLAG", cast=bool, default=True)
DATABASE_URL: str = settings.DATABASE_URL
PROJECT_NAME: str = os.getenv("PROJECT_NAME", default="MboaGov_Fiscal")

# logging configuration
LOGGING_LEVEL = logging.DEBUG if DEBUG else logging.INFO
BASE_URL = "http://fiscalis.dgi.cm/modules/immatriculation/Consultation/listecontribuable.aspx"
TAXPAYER_OUTPUT_DIR = "data/dgi_archives"
os.makedirs(TAXPAYER_OUTPUT_DIR, exist_ok=True)
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
)
