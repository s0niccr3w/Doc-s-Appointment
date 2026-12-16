from datetime import datetime, time

from app.dtos._base import ApiModel


class CreateAppointmentRequestDto(ApiModel):
    request_date: datetime
    start_time: time
    end_time: time
