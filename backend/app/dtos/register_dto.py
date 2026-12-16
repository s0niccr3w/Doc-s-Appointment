from typing import Annotated

from pydantic import StringConstraints

from app.dtos._base import ApiModel, EmailAddress, RequiredStr


class RegisterDto(ApiModel):
    email: EmailAddress
    password: Annotated[RequiredStr, StringConstraints(min_length=3)]
    name: RequiredStr
    role: RequiredStr
