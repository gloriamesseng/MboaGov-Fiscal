from datetime import datetime
from db.base import Base
from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Float,
)
    
class TaxObligation(Base):
    __tablename__ = "tax_obligations"

    id = Column(Integer, primary_key=True)
    niu = Column(String, index=True, nullable=False)

    tax_type = Column(String)
    status = Column(String)

    amount = Column(Float)
    period = Column(String)

    last_updated_at = Column(DateTime, default=datetime.utcnow)

