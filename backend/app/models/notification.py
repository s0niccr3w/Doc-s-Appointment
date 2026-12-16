from __future__ import annotations

from datetime import datetime, time, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data.database import Base

if TYPE_CHECKING:
    from app.models.appointment import Appointment
    from app.models.user import User


def _utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Notification(Base):
    __tablename__ = "Notifications"

    id: Mapped[int] = mapped_column("Id", primary_key=True)
    user_id: Mapped[int] = mapped_column("UserId", ForeignKey("Users.Id"))
    title: Mapped[str] = mapped_column("Title", Text)
    message: Mapped[str] = mapped_column("Message", Text)
    doctor_name: Mapped[str | None] = mapped_column("DoctorName", Text, nullable=True)
    patient_name: Mapped[str | None] = mapped_column("PatientName", Text, nullable=True)
    appointment_date: Mapped[datetime] = mapped_column("AppointmentDate", DateTime)
    appointment_start_time: Mapped[time] = mapped_column("AppointmentStartTime", Time)
    appointment_end_time: Mapped[time] = mapped_column("AppointmentEndTime", Time)
    related_appointment_id: Mapped[int] = mapped_column(
        "RelatedAppointmentId", ForeignKey("Appointments.Id", ondelete="CASCADE")
    )
    created_at: Mapped[datetime] = mapped_column("CreatedAt", DateTime, default=_utc_now)

    user: Mapped[User | None] = relationship(foreign_keys=[user_id])
    appointment: Mapped[Appointment | None] = relationship(foreign_keys=[related_appointment_id])


Index("IX_Notifications_UserId", Notification.user_id)
Index("IX_Notifications_CreatedAt", Notification.created_at)
Index("IX_Notifications_RelatedAppointmentId", Notification.related_appointment_id)
