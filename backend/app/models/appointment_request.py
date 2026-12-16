from __future__ import annotations

from datetime import datetime, time
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data.database import Base
from app.enums.appointment_status import AppointmentStatus
from app.models._types import AppointmentStatusType

if TYPE_CHECKING:
    from app.models.user import User


class AppointmentRequest(Base):
    __tablename__ = "AppointmentRequests"

    id: Mapped[int] = mapped_column("Id", primary_key=True)
    patient_id: Mapped[int] = mapped_column("PatientId", ForeignKey("Users.Id"))
    request_date: Mapped[datetime] = mapped_column("RequestDate", DateTime)
    start_time: Mapped[time] = mapped_column("StartTime", Time)
    end_time: Mapped[time] = mapped_column("EndTime", Time)
    status: Mapped[AppointmentStatus] = mapped_column(
        "Status", AppointmentStatusType(), default=AppointmentStatus.PENDING
    )
    created_at: Mapped[datetime] = mapped_column("CreatedAt", DateTime, default=datetime.now)

    patient: Mapped[User | None] = relationship(foreign_keys=[patient_id])


Index("IX_AppointmentRequests_PatientId", AppointmentRequest.patient_id)
Index("IX_AppointmentRequests_Status", AppointmentRequest.status)
