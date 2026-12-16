from abc import ABC, abstractmethod

from app.dtos import LoginDto, LoginResponseDto, RegisterDto
from app.models import User


class IAuthService(ABC):
    @abstractmethod
    def login(self, dto: LoginDto) -> LoginResponseDto: ...

    @abstractmethod
    def register(self, dto: RegisterDto) -> User: ...
