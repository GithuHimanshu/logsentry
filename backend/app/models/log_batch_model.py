from datetime import datetime
from typing import Text
import uuid
from sqlalchemy import Integer, String, DateTime, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base


class LogBatch(Base):
    __tablename__ = "log_batches"

    id: Mapped[uuid.UUID] = mapped_column(Uuid,
                                          primary_key=True,
                                          default=uuid.uuid4,)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    total_entries: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0)
    processing_status: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="processing"
    )
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    entries: Mapped[list["LogEntry"]] = relationship(
        back_populates="batch",
        cascade="all, delete-orphan",
    )
