import logging
from dataclasses import dataclass
from datetime import datetime, time

from app.dtos import AssignAppointmentDto, AvailableDoctorDto
from app.enums.appointment_status import AppointmentStatus
from app.exceptions import BusinessException, ConflictException, NotFoundException
from app.models import Appointment, AppointmentRequest, DoctorAvailability, User
from app.repositories.interfaces import IRepository
from app.services.interfaces import IAdminService, INotificationService

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _MergedSlot:
    """A continuous block of availability built from one or more stored slots."""

    id: int
    start_time: time
    end_time: time


def _conflicts(start_time: time, end_time: time, appointment: Appointment) -> bool:
    """True if [start_time, end_time) overlaps the appointment's time range."""
    return (
        (appointment.start_time <= start_time < appointment.end_time)
        or (appointment.start_time < end_time <= appointment.end_time)
        or (start_time <= appointment.start_time and end_time >= appointment.end_time)
    )


class AdminService(IAdminService):
    def __init__(
        self,
        request_repository: IRepository[AppointmentRequest],
        availability_repository: IRepository[DoctorAvailability],
        appointment_repository: IRepository[Appointment],
        user_repository: IRepository[User],
        notification_service: INotificationService,
    ) -> None:
        self._request_repository = request_repository
        self._availability_repository = availability_repository
        self._appointment_repository = appointment_repository
        self._user_repository = user_repository
        self._notification_service = notification_service

    def get_pending_requests(self) -> list[AppointmentRequest]:
        try:
            return self._request_repository.find(AppointmentRequest.status == AppointmentStatus.PENDING)
        except Exception as ex:
            logger.exception("Error getting pending requests")
            raise BusinessException("Failed to retrieve pending requests") from ex

    def get_available_doctors(self, date: datetime, start_time: time, end_time: time) -> list[AvailableDoctorDto]:
        try:
            all_availability_slots = self._availability_repository.find(DoctorAvailability.available_date == date)

            slots_by_doctor: dict[int, list[DoctorAvailability]] = {}
            for slot in all_availability_slots:
                slots_by_doctor.setdefault(slot.doctor_id, []).append(slot)

            available_doctors: list[AvailableDoctorDto] = []

            for doctor_id, doctor_slots in slots_by_doctor.items():
                merged_slots = self._merge_adjacent_slots(doctor_slots)

                fits_in_any_slot = any(
                    slot.start_time <= start_time and slot.end_time >= end_time for slot in merged_slots
                )
                if not fits_in_any_slot:
                    continue

                doctor_appointments = self._appointment_repository.find(
                    Appointment.doctor_id == doctor_id,
                    Appointment.appointment_date == date,
                )
                if any(_conflicts(start_time, end_time, apt) for apt in doctor_appointments):
                    continue

                doctor = self._user_repository.get_by_id(doctor_id)
                if doctor is not None:
                    covering_slot = next(
                        (s for s in doctor_slots if s.start_time <= start_time and s.end_time >= end_time),
                        doctor_slots[0],
                    )
                    available_doctors.append(
                        AvailableDoctorDto(id=covering_slot.id, doctor_id=doctor_id, doctor_name=doctor.name)
                    )

            return available_doctors
        except Exception as ex:
            logger.exception(
                "Error getting available doctors for date: %s, time: %s-%s", date, start_time, end_time
            )
            raise BusinessException("Failed to retrieve available doctors") from ex

    @staticmethod
    def _merge_adjacent_slots(slots: list[DoctorAvailability]) -> list[_MergedSlot]:
        """Merge overlapping or touching slots (10-12 + 12-14 becomes 10-14)."""
        if not slots:
            return []

        sorted_slots = sorted(slots, key=lambda s: s.start_time)
        merged: list[_MergedSlot] = []
        first = sorted_slots[0]
        current = _MergedSlot(first.id, first.start_time, first.end_time)

        for next_slot in sorted_slots[1:]:
            if current.end_time >= next_slot.start_time:
                current = _MergedSlot(current.id, current.start_time, max(current.end_time, next_slot.end_time))
            else:
                merged.append(current)
                current = _MergedSlot(next_slot.id, next_slot.start_time, next_slot.end_time)

        merged.append(current)
        return merged

    def assign_appointment(self, dto: AssignAppointmentDto) -> Appointment:
        try:
            request = self._request_repository.get_by_id(dto.request_id)
            if request is None:
                raise NotFoundException("Appointment request not found")

            availability = self._availability_repository.get_by_id(dto.availability_id)
            if availability is None:
                raise NotFoundException("Availability slot not found")

            doctor_appointments = self._appointment_repository.find(
                Appointment.doctor_id == dto.doctor_id,
                Appointment.appointment_date == request.request_date,
            )
            if any(_conflicts(request.start_time, request.end_time, apt) for apt in doctor_appointments):
                raise ConflictException("Doctor already has an appointment at this time")

            appointment = Appointment(
                request_id=dto.request_id,
                patient_id=request.patient_id,
                doctor_id=dto.doctor_id,
                appointment_date=request.request_date,
                start_time=request.start_time,
                end_time=request.end_time,
                status=AppointmentStatus.SCHEDULED,
            )
            created = self._appointment_repository.add(appointment)

            request.status = AppointmentStatus.APPROVED
            self._request_repository.update(request)

            self._notification_service.create_appointment_confirmed_notifications(created.id)

            return created
        except (NotFoundException, ConflictException):
            raise
        except Exception as ex:
            logger.exception("Error assigning appointment for request: %s", dto.request_id)
            raise BusinessException("Failed to assign appointment") from ex

    def get_all_appointments(self) -> list[Appointment]:
        try:
            return self._appointment_repository.get_all()
        except Exception as ex:
            logger.exception("Error getting all appointments")
            raise BusinessException("Failed to retrieve appointments") from ex
