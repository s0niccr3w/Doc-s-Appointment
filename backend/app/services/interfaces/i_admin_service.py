from abc import ABC, abstractmethod
from datetime import datetime, time

from app.dtos import AssignAppointmentDto, AvailableDoctorDto
from app.models import Appointment, AppointmentRequest


class IAdminService(ABC):
    @abstractmethod
    def get_pending_requests(self) -> list[AppointmentRequest]: ...

    @abstractmethod
    def get_available_doctors(self, date: datetime, start_time: time, end_time: time) -> list[AvailableDoctorDto]: ...

    @abstractmethod
    def assign_appointment(self, dto: AssignAppointmentDto) -> Appointment: ...

    @abstractmethod
    def get_all_appointments(self) -> list[Appointment]: ...
