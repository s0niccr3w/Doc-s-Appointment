from __future__ import annotations

from datetime import datetime, time
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class DoctorAvailability(Base):
    __tablename__ = "DoctorAvailability"

    id: Mapped[int] = mapped_column("Id", primary_key=True)
    doctor_id: Mapped[int] = mapped_column("DoctorId", ForeignKey("Users.Id"))
    available_date: Mapped[datetime] = mapped_column("AvailableDate", DateTime)
    start_time: Mapped[time] = mapped_column("StartTime", Time)
    end_time: Mapped[time] = mapped_column("EndTime", Time)
    created_at: Mapped[datetime] = mapped_column("CreatedAt", DateTime, default=datetime.now)

    doctor: Mapped[User | None] = relationship(foreign_keys=[doctor_id])


Index("IX_DoctorAvailability_DoctorId", DoctorAvailability.doctor_id)
Index("IX_DoctorAvailability_AvailableDate", DoctorAvailability.available_date)
