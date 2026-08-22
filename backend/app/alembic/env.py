from db.base import Base
from core.config import DATABASE_URL
from sqlalchemy import engine_from_config, pool
from alembic import context
import models  # noqa: F401
import db.db_sync as db
print("DB FILE:", db.__file__)
print("BASE:", Base)
print("TABLES:", Base.metadata.tables)
config = context.config
target_metadata = Base.metadata