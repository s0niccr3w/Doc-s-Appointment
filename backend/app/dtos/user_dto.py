from app.dtos._base import ApiModel


class UserDto(ApiModel):
    id: int
    email: str
    name: str
    role: str
