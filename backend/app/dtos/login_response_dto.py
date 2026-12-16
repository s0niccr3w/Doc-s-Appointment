from app.dtos._base import ApiModel
from app.dtos.user_dto import UserDto


class LoginResponseDto(ApiModel):
    token: str
    user: UserDto
