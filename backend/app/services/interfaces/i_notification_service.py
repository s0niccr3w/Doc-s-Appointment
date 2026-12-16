from abc import ABC, abstractmethod

from app.models import Notification


class INotificationService(ABC):
    @abstractmethod
    def create_appointment_confirmed_notifications(self, appointment_id: int) -> None: ...

    @abstractmethod
    def get_my_notifications(self, user_id: int) -> list[Notification]: ...

    @abstractmethod
    def get_unread_count(self, user_id: int) -> int: ...

    @abstractmethod
    def delete_notification(self, notification_id: int, user_id: int) -> None: ...
