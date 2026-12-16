"""Domain models. Importing this package registers every table on ``Base.metadata``."""

from app.models.appointment import Appointment
from app.models.appointment_request import AppointmentRequest
from app.models.doctor_availability import DoctorAvailability
from app.models.notification import Notification
from app.models.user import User

__all__ = ["Appointment", "AppointmentRequest", "DoctorAvailability", "Notification", "User"]
