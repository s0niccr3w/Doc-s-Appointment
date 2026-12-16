from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import get_patient_service
from app.core.security import authorize, get_current_user_id
from app.dtos import CreateAppointmentRequestDto
from app.schemas import AppointmentRequestSchema, AppointmentSchema
from app.services.interfaces import IPatientService

router = APIRouter(prefix="/api/patient", tags=["Patient"], dependencies=[Depends(authorize("Patient"))])


@router.post("/request", response_model=AppointmentRequestSchema, status_code=status.HTTP_201_CREATED)
def create_request(
    dto: CreateAppointmentRequestDto,
    response: Response,
    user_id: int = Depends(get_current_user_id),
    patient_service: IPatientService = Depends(get_patient_service),
):
    result = patient_service.create_request(user_id, dto)
    response.headers["Location"] = f"/api/patient/my-requests?id={result.id}"
    return result


@router.get("/my-requests", response_model=list[AppointmentRequestSchema])
def get_my_requests(
    user_id: int = Depends(get_current_user_id),
    patient_service: IPatientService = Depends(get_patient_service),
):
    return patient_service.get_my_requests(user_id)


@router.get("/my-appointments", response_model=list[AppointmentSchema])
def get_my_appointments(
    user_id: int = Depends(get_current_user_id),
    patient_service: IPatientService = Depends(get_patient_service),
):
    return patient_service.get_my_appointments(user_id)
