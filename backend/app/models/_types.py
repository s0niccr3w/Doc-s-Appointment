from sqlalchemy import Integer
from sqlalchemy.types import TypeDecorator

from app.enums.appointment_status import AppointmentStatus


class AppointmentStatusType(TypeDecorator):
    """Persists ``AppointmentStatus`` as a plain integer column."""

    impl = Integer
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return None if value is None else int(value)

    def process_result_value(self, value, dialect):
        return None if value is None else AppointmentStatus(value)
