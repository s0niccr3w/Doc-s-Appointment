import logging

from app.dtos import LoginDto, LoginResponseDto, RegisterDto, UserDto
from app.exceptions import BusinessException, ConflictException, UnauthorizedException, ValidationException
from app.helpers.jwt_helper import JwtHelper
from app.models import User
from app.repositories.interfaces import IRepository
from app.services.interfaces import IAuthService

logger = logging.getLogger(__name__)

VALID_ROLES = ("Patient", "Doctor", "Admin")


class AuthService(IAuthService):
    def __init__(self, user_repository: IRepository[User], jwt_helper: JwtHelper) -> None:
        self._user_repository = user_repository
        self._jwt_helper = jwt_helper

    def login(self, dto: LoginDto) -> LoginResponseDto:
        try:
            user = self._user_repository.first_or_default(User.email == dto.email)
            if user is None:
                raise UnauthorizedException("Invalid email or password")

            if not user.verify_password(dto.password):
                raise UnauthorizedException("Invalid email or password")

            token = self._jwt_helper.generate_token(user)
            return LoginResponseDto(
                token=token,
                user=UserDto(id=user.id, email=user.email, name=user.name, role=user.role),
            )
        except UnauthorizedException:
            raise
        except Exception as ex:
            logger.exception("Error during login for email: %s", dto.email)
            raise BusinessException("An error occurred during login") from ex

    def register(self, dto: RegisterDto) -> User:
        try:
            existing_user = self._user_repository.first_or_default(User.email == dto.email)
            if existing_user is not None:
                raise ConflictException("Email already exists")

            if dto.role not in VALID_ROLES:
                raise ValidationException("Invalid role. Must be Patient, Doctor, or Admin")

            user = User(email=dto.email, name=dto.name, role=dto.role, password_hash="")
            user.set_password(dto.password)
            return self._user_repository.add(user)
        except (ConflictException, ValidationException):
            raise
        except Exception as ex:
            logger.exception("Error during registration for email: %s", dto.email)
            raise BusinessException("An error occurred during registration") from ex
