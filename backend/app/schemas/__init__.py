"""Response schemas for the domain models.

The API returns entities directly (an appointment, a request...). These
Pydantic models describe that JSON and are filled straight from the ORM
objects (``from_attributes``).
"""

from datetime import datetime, time

from app.dtos._base import ApiModel
from app.enums.appointment_status import AppointmentStatus


class AppointmentRequestSchema(ApiModel):
    id: int
    patient_id: int
    request_date: datetime
    start_time: time
    end_time: time
    status: AppointmentStatus
    created_at: datetime


class DoctorAvailabilitySchema(ApiModel):
    id: int
    doctor_id: int
    available_date: datetime
    start_time: time
    end_time: time
    created_at: datetime


class AppointmentSchema(ApiModel):
    id: int
    request_id: int
    patient_id: int
    doctor_id: int
    appointment_date: datetime
    start_time: time
    end_time: time
    status: AppointmentStatus
    created_at: datetime


class NotificationSchema(ApiModel):
    id: int
    user_id: int
    title: str
    message: str
    doctor_name: str | None = None
    patient_name: str | None = None
    appointment_date: datetime
    appointment_start_time: time
    appointment_end_time: time
    related_appointment_id: int
    created_at: datetime


__all__ = [
    "AppointmentRequestSchema",
    "AppointmentSchema",
    "DoctorAvailabilitySchema",
    "NotificationSchema",
]
