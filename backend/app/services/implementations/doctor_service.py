import logging

from app.dtos import CreateAvailabilityDto
from app.exceptions import BusinessException, ConflictException, NotFoundException, UnauthorizedException
from app.models import Appointment, DoctorAvailability
from app.repositories.interfaces import IRepository
from app.services.interfaces import IDoctorService

logger = logging.getLogger(__name__)


class DoctorService(IDoctorService):
    def __init__(
        self,
        availability_repository: IRepository[DoctorAvailability],
        appointment_repository: IRepository[Appointment],
    ) -> None:
        self._availability_repository = availability_repository
        self._appointment_repository = appointment_repository

    def add_availability(self, doctor_id: int, dto: CreateAvailabilityDto) -> DoctorAvailability:
        try:
            existing_availability = self._availability_repository.find(
                DoctorAvailability.doctor_id == doctor_id,
                DoctorAvailability.available_date == dto.available_date,
            )

            # Slots that only touch (10:00-12:00 and 12:00-14:00) are allowed.
            has_overlap = any(
                dto.start_time < avail.end_time and dto.end_time > avail.start_time
                for avail in existing_availability
            )
            if has_overlap:
                raise ConflictException(
                    "This time overlaps with your existing availability. "
                    "Please choose a different time or delete the overlapping slot first."
                )

            availability = DoctorAvailability(
                doctor_id=doctor_id,
                available_date=dto.available_date,
                start_time=dto.start_time,
                end_time=dto.end_time,
            )
            return self._availability_repository.add(availability)
        except ConflictException:
            raise
        except Exception as ex:
            logger.exception("Error adding availability for doctor: %s", doctor_id)
            raise BusinessException("Failed to add availability") from ex

    def get_availability_by_id(self, availability_id: int) -> DoctorAvailability | None:
        try:
            return self._availability_repository.get_by_id(availability_id)
        except Exception as ex:
            logger.exception("Error getting availability: %s", availability_id)
            raise BusinessException("Failed to retrieve availability") from ex

    def get_my_availability(self, doctor_id: int) -> list[DoctorAvailability]:
        try:
            return self._availability_repository.find(DoctorAvailability.doctor_id == doctor_id)
        except Exception as ex:
            logger.exception("Error getting availability for doctor: %s", doctor_id)
            raise BusinessException("Failed to retrieve availability") from ex

    def get_my_appointments(self, doctor_id: int) -> list[Appointment]:
        try:
            return self._appointment_repository.find(Appointment.doctor_id == doctor_id)
        except Exception as ex:
            logger.exception("Error getting appointments for doctor: %s", doctor_id)
            raise BusinessException("Failed to retrieve appointments") from ex

    def delete_availability(self, doctor_id: int, availability_id: int) -> None:
        try:
            availability = self._availability_repository.get_by_id(availability_id)
            if availability is None:
                raise NotFoundException("Availability slot not found")

            if availability.doctor_id != doctor_id:
                raise UnauthorizedException("You are not authorized to delete this availability")

            appointments = self._appointment_repository.find(
                Appointment.doctor_id == doctor_id,
                Appointment.appointment_date == availability.available_date,
                Appointment.start_time < availability.end_time,
                Appointment.end_time > availability.start_time,
            )
            if appointments:
                raise ConflictException("Cannot delete availability slot with existing appointments")

            if not self._availability_repository.delete(availability_id):
                raise BusinessException("Failed to delete availability")
        except (NotFoundException, UnauthorizedException, ConflictException):
            raise
        except Exception as ex:
            logger.exception("Error deleting availability %s for doctor: %s", availability_id, doctor_id)
            raise BusinessException("An error occurred while deleting availability") from ex
