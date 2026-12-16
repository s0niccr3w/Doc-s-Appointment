from datetime import datetime, time

from app.dtos._base import ApiModel


class CreateAvailabilityDto(ApiModel):
    available_date: datetime
    start_time: time
    end_time: time
