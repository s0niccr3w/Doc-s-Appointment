import logging

from app.exceptions import BusinessException, NotFoundException, UnauthorizedException
from app.models import Appointment, Notification, User
from app.repositories.interfaces import IRepository
from app.services.interfaces import INotificationService

logger = logging.getLogger(__name__)


class NotificationService(INotificationService):
    def __init__(
        self,
        notification_repository: IRepository[Notification],
        appointment_repository: IRepository[Appointment],
        user_repository: IRepository[User],
    ) -> None:
        self._notification_repository = notification_repository
        self._appointment_repository = appointment_repository
        self._user_repository = user_repository

    def create_appointment_confirmed_notifications(self, appointment_id: int) -> None:
        try:
            appointment = self._appointment_repository.get_by_id(appointment_id)
            if appointment is None:
                raise NotFoundException("Appointment not found")

            patient = self._user_repository.get_by_id(appointment.patient_id)
            doctor = self._user_repository.get_by_id(appointment.doctor_id)
            if patient is None or doctor is None:
                raise NotFoundException("Patient or Doctor not found")

            self._notification_repository.add(
                Notification(
                    user_id=appointment.patient_id,
                    title="Appointment Confirmed",
                    message="Your appointment has been confirmed!",
                    doctor_name=doctor.name,
                    patient_name=None,
                    appointment_date=appointment.appointment_date,
                    appointment_start_time=appointment.start_time,
                    appointment_end_time=appointment.end_time,
                    related_appointment_id=appointment_id,
                )
            )

            self._notification_repository.add(
                Notification(
                    user_id=appointment.doctor_id,
                    title="New Appointment",
                    message="You have a new appointment!",
                    doctor_name=None,
                    patient_name=patient.name,
                    appointment_date=appointment.appointment_date,
                    appointment_start_time=appointment.start_time,
                    appointment_end_time=appointment.end_time,
                    related_appointment_id=appointment_id,
                )
            )

            logger.info("Created notifications for appointment %s", appointment_id)
        except Exception:
            logger.exception("Error creating notifications for appointment %s", appointment_id)
            raise

    def get_my_notifications(self, user_id: int) -> list[Notification]:
        try:
            notifications = self._notification_repository.find(Notification.user_id == user_id)
            return sorted(notifications, key=lambda n: n.created_at, reverse=True)
        except Exception as ex:
            logger.exception("Error getting notifications for user %s", user_id)
            raise BusinessException("Failed to retrieve notifications") from ex

    def get_unread_count(self, user_id: int) -> int:
        try:
            return len(self._notification_repository.find(Notification.user_id == user_id))
        except Exception as ex:
            logger.exception("Error getting notification count for user %s", user_id)
            raise BusinessException("Failed to get notification count") from ex

    def delete_notification(self, notification_id: int, user_id: int) -> None:
        try:
            notification = self._notification_repository.get_by_id(notification_id)
            if notification is None:
                raise NotFoundException("Notification not found")

            if notification.user_id != user_id:
                raise UnauthorizedException("You are not authorized to delete this notification")

            if not self._notification_repository.delete(notification_id):
                raise BusinessException("Failed to delete notification")

            logger.info("Deleted notification %s for user %s", notification_id, user_id)
        except (NotFoundException, UnauthorizedException):
            raise
        except Exception as ex:
            logger.exception("Error deleting notification %s", notification_id)
            raise BusinessException("Failed to delete notification") from ex
