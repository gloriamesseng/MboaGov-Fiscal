from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Float,
    Date,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from db.base import Base
class TaxpayerSnapshot(Base):
    __tablename__ = "taxpayer_snapshots"

    __table_args__ = (
        UniqueConstraint(
            "niu",
            "snapshot_month",
            name="uq_taxpayer_snapshot",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    niu: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    legal_name: Mapped[str] = mapped_column(String(255))
    tax_center: Mapped[str] = mapped_column(String(255))
    status: Mapped[str| None] = mapped_column(String(100))
    region: Mapped[str | None] = mapped_column(String(255))
    department: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(100))
    snapshot_month: Mapped[Date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    imported_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )
    
class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"

    id = Column(Integer, primary_key=True)

    file_name = Column(String, unique=True, nullable=False)

    checksum = Column(String, nullable=False)

    processed_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )