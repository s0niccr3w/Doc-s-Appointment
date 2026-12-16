from abc import ABC, abstractmethod

from app.dtos import CreateAvailabilityDto
from app.models import Appointment, DoctorAvailability


class IDoctorService(ABC):
    @abstractmethod
    def add_availability(self, doctor_id: int, dto: CreateAvailabilityDto) -> DoctorAvailability: ...

    @abstractmethod
    def get_availability_by_id(self, availability_id: int) -> DoctorAvailability | None: ...

    @abstractmethod
    def get_my_availability(self, doctor_id: int) -> list[DoctorAvailability]: ...

    @abstractmethod
    def get_my_appointments(self, doctor_id: int) -> list[Appointment]: ...

    @abstractmethod
    def delete_availability(self, doctor_id: int, availability_id: int) -> None: ...
