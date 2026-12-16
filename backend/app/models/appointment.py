from __future__ import annotations

from datetime import datetime, time
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data.database import Base
from app.enums.appointment_status import AppointmentStatus
from app.models._types import AppointmentStatusType

if TYPE_CHECKING:
    from app.models.appointment_request import AppointmentRequest
    from app.models.user import User


class Appointment(Base):
    __tablename__ = "Appointments"

    id: Mapped[int] = mapped_column("Id", primary_key=True)
    request_id: Mapped[int] = mapped_column("RequestId", ForeignKey("AppointmentRequests.Id"))
    patient_id: Mapped[int] = mapped_column("PatientId", ForeignKey("Users.Id"))
    doctor_id: Mapped[int] = mapped_column("DoctorId", ForeignKey("Users.Id"))
    appointment_date: Mapped[datetime] = mapped_column("AppointmentDate", DateTime)
    start_time: Mapped[time] = mapped_column("StartTime", Time)
    end_time: Mapped[time] = mapped_column("EndTime", Time)
    status: Mapped[AppointmentStatus] = mapped_column(
        "Status", AppointmentStatusType(), default=AppointmentStatus.SCHEDULED
    )
    created_at: Mapped[datetime] = mapped_column("CreatedAt", DateTime, default=datetime.now)

    request: Mapped[AppointmentRequest | None] = relationship(foreign_keys=[request_id])
    patient: Mapped[User | None] = relationship(foreign_keys=[patient_id])
    doctor: Mapped[User | None] = relationship(foreign_keys=[doctor_id])


Index("IX_Appointments_RequestId", Appointment.request_id)
Index("IX_Appointments_PatientId", Appointment.patient_id)
Index("IX_Appointments_DoctorId", Appointment.doctor_id)
