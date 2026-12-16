from abc import ABC, abstractmethod

from app.dtos import CreateAppointmentRequestDto
from app.models import Appointment, AppointmentRequest


class IPatientService(ABC):
    @abstractmethod
    def create_request(self, patient_id: int, dto: CreateAppointmentRequestDto) -> AppointmentRequest: ...

    @abstractmethod
    def get_my_requests(self, patient_id: int) -> list[AppointmentRequest]: ...

    @abstractmethod
    def get_my_appointments(self, patient_id: int) -> list[Appointment]: ...
