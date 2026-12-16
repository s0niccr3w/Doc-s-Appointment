import re
from datetime import datetime, time

from fastapi import APIRouter, Depends, Query, Response, status
from fastapi.responses import JSONResponse

from app.core.dependencies import get_admin_service
from app.core.security import authorize
from app.dtos import AssignAppointmentDto, AvailableDoctorDto
from app.schemas import AppointmentRequestSchema, AppointmentSchema
from app.services.interfaces import IAdminService

router = APIRouter(prefix="/api/admin", tags=["Admin"], dependencies=[Depends(authorize("Admin"))])

_TIME_PATTERN = re.compile(r"^\s*(\d{1,2}):(\d{1,2})(?::(\d{1,2})(?:\.(\d{1,7}))?)?\s*$")


def parse_time(value: str) -> time | None:
    """Parse "HH:MM", "HH:MM:SS" or "HH:MM:SS.fffffff"; ``None`` if invalid."""
    match = _TIME_PATTERN.match(value or "")
    if not match:
        return None
    hours, minutes = int(match.group(1)), int(match.group(2))
    seconds = int(match.group(3) or 0)
    fraction = (match.group(4) or "").ljust(6, "0")[:6]
    if hours > 23 or minutes > 59 or seconds > 59:
        return None
    return time(hours, minutes, seconds, int(fraction or 0))


@router.get("/pending-requests", response_model=list[AppointmentRequestSchema])
def get_pending_requests(admin_service: IAdminService = Depends(get_admin_service)):
    return admin_service.get_pending_requests()


@router.get(
    "/available-doctors",
    response_model=list[AvailableDoctorDto],
    responses={400: {"description": "Invalid time format"}},
)
def get_available_doctors(
    date: datetime = Query(...),
    start_time: str = Query(..., alias="startTime"),
    end_time: str = Query(..., alias="endTime"),
    admin_service: IAdminService = Depends(get_admin_service),
):
    start, end = parse_time(start_time), parse_time(end_time)
    if start is None or end is None:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"error": "Invalid time format"})
    return admin_service.get_available_doctors(date, start, end)


@router.post(
    "/assign",
    response_model=AppointmentSchema,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"description": "Request or slot not found"}, 409: {"description": "Doctor is busy"}},
)
def assign_appointment(
    dto: AssignAppointmentDto,
    response: Response,
    admin_service: IAdminService = Depends(get_admin_service),
):
    appointment = admin_service.assign_appointment(dto)
    response.headers["Location"] = f"/api/admin/all-appointments?id={appointment.id}"
    return appointment


@router.get("/all-appointments", response_model=list[AppointmentSchema])
def get_all_appointments(admin_service: IAdminService = Depends(get_admin_service)):
    return admin_service.get_all_appointments()
