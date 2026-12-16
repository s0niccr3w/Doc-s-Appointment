import logging

from app.dtos import CreateAppointmentRequestDto
from app.enums.appointment_status import AppointmentStatus
from app.exceptions import BusinessException
from app.models import Appointment, AppointmentRequest
from app.repositories.interfaces import IRepository
from app.services.interfaces import IPatientService

logger = logging.getLogger(__name__)


class PatientService(IPatientService):
    def __init__(
        self,
        request_repository: IRepository[AppointmentRequest],
        appointment_repository: IRepository[Appointment],
    ) -> None:
        self._request_repository = request_repository
        self._appointment_repository = appointment_repository

    def create_request(self, patient_id: int, dto: CreateAppointmentRequestDto) -> AppointmentRequest:
        try:
            request = AppointmentRequest(
                patient_id=patient_id,
                request_date=dto.request_date,
                start_time=dto.start_time,
                end_time=dto.end_time,
                status=AppointmentStatus.PENDING,
            )
            return self._request_repository.add(request)
        except Exception as ex:
            logger.exception("Error creating appointment request for patient: %s", patient_id)
            raise BusinessException("Failed to create appointment request") from ex

    def get_my_requests(self, patient_id: int) -> list[AppointmentRequest]:
        try:
            return self._request_repository.find(AppointmentRequest.patient_id == patient_id)
        except Exception as ex:
            logger.exception("Error getting requests for patient: %s", patient_id)
            raise BusinessException("Failed to retrieve appointment requests") from ex

    def get_my_appointments(self, patient_id: int) -> list[Appointment]:
        try:
            return self._appointment_repository.find(Appointment.patient_id == patient_id)
        except Exception as ex:
            logger.exception("Error getting appointments for patient: %s", patient_id)
            raise BusinessException("Failed to retrieve appointments") from ex
