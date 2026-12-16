from app.dtos._base import ApiModel


class AvailableDoctorDto(ApiModel):
    id: int
    doctor_id: int
    doctor_name: str
