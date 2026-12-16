from app.dtos._base import ApiModel


class AssignAppointmentDto(ApiModel):
    request_id: int
    doctor_id: int
    availability_id: int
