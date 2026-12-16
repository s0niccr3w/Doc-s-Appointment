"""Dependency registrations: which implementation backs each interface.

Every repository and service lives for one request and shares that request's
database session. ``JwtHelper`` is a singleton (see ``core.security``).
"""

from collections.abc import Callable
from typing import TypeVar

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.security import get_jwt_helper
from app.data.database import get_db
from app.helpers.jwt_helper import JwtHelper
from app.models import Appointment, AppointmentRequest, DoctorAvailability, Notification, User
from app.repositories.implementations import Repository
from app.repositories.interfaces import IRepository
from app.services.implementations import (
    AdminService,
    AuthService,
    DoctorService,
    NotificationService,
    PatientService,
)
from app.services.interfaces import (
    IAdminService,
    IAuthService,
    IDoctorService,
    INotificationService,
    IPatientService,
)

T = TypeVar("T")


# --- Repositories -----------------------------------------------------------

def repository_provider(model: type[T]) -> Callable[[Session], IRepository[T]]:
    def _provide(db: Session = Depends(get_db)) -> IRepository[T]:
        return Repository(db, model)

    _provide.__name__ = f"get_{model.__name__.lower()}_repository"
    return _provide


get_user_repository = repository_provider(User)
get_availability_repository = repository_provider(DoctorAvailability)
get_request_repository = repository_provider(AppointmentRequest)
get_appointment_repository = repository_provider(Appointment)
get_notification_repository = repository_provider(Notification)


# --- Services ---------------------------------------------------------------

def get_auth_service(
    user_repository: IRepository[User] = Depends(get_user_repository),
    jwt_helper: JwtHelper = Depends(get_jwt_helper),
) -> IAuthService:
    return AuthService(user_repository, jwt_helper)


def get_patient_service(
    request_repository: IRepository[AppointmentRequest] = Depends(get_request_repository),
    appointment_repository: IRepository[Appointment] = Depends(get_appointment_repository),
) -> IPatientService:
    return PatientService(request_repository, appointment_repository)


def get_doctor_service(
    availability_repository: IRepository[DoctorAvailability] = Depends(get_availability_repository),
    appointment_repository: IRepository[Appointment] = Depends(get_appointment_repository),
) -> IDoctorService:
    return DoctorService(availability_repository, appointment_repository)


def get_notification_service(
    notification_repository: IRepository[Notification] = Depends(get_notification_repository),
    appointment_repository: IRepository[Appointment] = Depends(get_appointment_repository),
    user_repository: IRepository[User] = Depends(get_user_repository),
) -> INotificationService:
    return NotificationService(notification_repository, appointment_repository, user_repository)


def get_admin_service(
    request_repository: IRepository[AppointmentRequest] = Depends(get_request_repository),
    availability_repository: IRepository[DoctorAvailability] = Depends(get_availability_repository),
    appointment_repository: IRepository[Appointment] = Depends(get_appointment_repository),
    user_repository: IRepository[User] = Depends(get_user_repository),
    notification_service: INotificationService = Depends(get_notification_service),
) -> IAdminService:
    return AdminService(
        request_repository,
        availability_repository,
        appointment_repository,
        user_repository,
        notification_service,
    )
