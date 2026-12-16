from app.controllers.admin_controller import router as admin_router
from app.controllers.auth_controller import router as auth_router
from app.controllers.doctor_controller import router as doctor_router
from app.controllers.notification_controller import router as notification_router
from app.controllers.patient_controller import router as patient_router

ROUTERS = [auth_router, patient_router, doctor_router, admin_router, notification_router]

__all__ = ["ROUTERS"]
