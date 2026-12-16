from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import get_doctor_service
from app.core.problem_details import not_found_problem
from app.core.security import authorize, get_current_user_id
from app.dtos import CreateAvailabilityDto
from app.schemas import AppointmentSchema, DoctorAvailabilitySchema
from app.services.interfaces import IDoctorService

router = APIRouter(prefix="/api/doctor", tags=["Doctor"], dependencies=[Depends(authorize("Doctor"))])


@router.post(
    "/availability",
    response_model=DoctorAvailabilitySchema,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Overlaps an existing slot"}},
)
def add_availability(
    dto: CreateAvailabilityDto,
    response: Response,
    user_id: int = Depends(get_current_user_id),
    doctor_service: IDoctorService = Depends(get_doctor_service),
):
    result = doctor_service.add_availability(user_id, dto)
    response.headers["Location"] = f"/api/doctor/availability/{result.id}"
    return result


@router.get(
    "/availability/{id}",
    response_model=DoctorAvailabilitySchema,
    responses={404: {"description": "Not found"}},
)
def get_availability(id: int, doctor_service: IDoctorService = Depends(get_doctor_service)):
    availability = doctor_service.get_availability_by_id(id)
    if availability is None:
        return not_found_problem()
    return availability


@router.get("/availability", response_model=list[DoctorAvailabilitySchema])
def get_my_availability(
    user_id: int = Depends(get_current_user_id),
    doctor_service: IDoctorService = Depends(get_doctor_service),
):
    return doctor_service.get_my_availability(user_id)


@router.get("/my-appointments", response_model=list[AppointmentSchema])
def get_my_appointments(
    user_id: int = Depends(get_current_user_id),
    doctor_service: IDoctorService = Depends(get_doctor_service),
):
    return doctor_service.get_my_appointments(user_id)


@router.delete(
    "/availability/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Not found"}, 409: {"description": "Slot has appointments"}},
)
def delete_availability(
    id: int,
    user_id: int = Depends(get_current_user_id),
    doctor_service: IDoctorService = Depends(get_doctor_service),
) -> Response:
    doctor_service.delete_availability(user_id, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
