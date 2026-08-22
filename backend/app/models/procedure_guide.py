from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from db.base import Base

class ProcedureGuide(Base):
    __tablename__ = "procedure_guides"

    id = Column(Integer, primary_key=True)

    search_term = Column(String, index=True)
    title = Column(String)

    required_documents = Column(String)
    fees = Column(String)
    steps = Column(String)

    last_updated_at = Column(DateTime, default=datetime.utcnow)