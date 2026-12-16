from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse

from app.core.dependencies import get_auth_service
from app.dtos import LoginDto, LoginResponseDto, RegisterDto
from app.services.interfaces import IAuthService

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post(
    "/login",
    response_model=LoginResponseDto,
    responses={401: {"description": "Invalid email or password"}},
)
def login(dto: LoginDto, auth_service: IAuthService = Depends(get_auth_service)) -> LoginResponseDto:
    return auth_service.login(dto)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    responses={400: {"description": "Invalid role"}, 409: {"description": "Email already exists"}},
)
def register(dto: RegisterDto, auth_service: IAuthService = Depends(get_auth_service)) -> JSONResponse:
    user = auth_service.register(dto)
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"message": "User registered successfully"},
        headers={"Location": f"/api/auth/register?id={user.id}"},
    )
