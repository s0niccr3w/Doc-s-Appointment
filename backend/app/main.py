"""Application entry point: configuration, middleware pipeline and routing.

Run from the ``backend`` folder with:

    uvicorn app.main:app --reload --port 5085
"""

import logging

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.controllers import ROUTERS
from app.core.config import get_settings
from app.core.problem_details import validation_problem_handler
from app.core.security import (
    AuthenticationChallenge,
    AuthorizationForbidden,
    authentication_challenge_handler,
    authorization_forbidden_handler,
)
from app.middleware.exception_handling_middleware import ExceptionHandlingMiddleware


def create_app() -> FastAPI:
    settings = get_settings()

    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )

    docs_enabled = settings.is_development
    app = FastAPI(
        title="Doc's Appointment API",
        version="1.0.0",
        description="Doctor-patient appointment scheduling API.",
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )

    app.add_exception_handler(RequestValidationError, validation_problem_handler)
    app.add_exception_handler(AuthenticationChallenge, authentication_challenge_handler)
    app.add_exception_handler(AuthorizationForbidden, authorization_forbidden_handler)

    # Middleware added last runs first: CORS -> exception handling -> routes.
    app.add_middleware(ExceptionHandlingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )

    for router in ROUTERS:
        app.include_router(router)

    return app


app = create_app()
