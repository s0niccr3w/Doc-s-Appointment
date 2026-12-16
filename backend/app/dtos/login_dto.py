from app.dtos._base import ApiModel, EmailAddress, RequiredStr


class LoginDto(ApiModel):
    email: EmailAddress
    password: RequiredStr
