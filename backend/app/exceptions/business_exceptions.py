"""Typed business exceptions, translated into HTTP responses by the middleware."""


class BusinessException(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFoundException(BusinessException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 404)


class ConflictException(BusinessException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 409)


class UnauthorizedException(BusinessException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 401)


class ValidationException(BusinessException):
    def __init__(self, message: str) -> None:
        super().__init__(message, 400)
