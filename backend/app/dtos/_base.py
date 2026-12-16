"""Shared building blocks for request/response DTOs.

JSON is camelCase on the wire (``requestDate``, ``startTime``...) while Python
attributes stay snake_case.
"""

from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, StringConstraints
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
        from_attributes=True,
    )


# A required string may not be empty or whitespace-only.
RequiredStr = Annotated[str, StringConstraints(strip_whitespace=False, min_length=1, pattern=r"\S")]


def _check_email_address(value: str) -> str:
    """Lenient e-mail check: exactly one '@' that is neither first nor last."""
    at = value.find("@")
    if at <= 0 or at == len(value) - 1 or at != value.rfind("@") or "\r" in value or "\n" in value:
        raise ValueError("The Email field is not a valid e-mail address.")
    return value


EmailAddress = Annotated[RequiredStr, AfterValidator(_check_email_address)]
