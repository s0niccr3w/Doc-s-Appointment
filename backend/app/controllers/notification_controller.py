from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import get_notification_service
from app.core.security import authorize, get_current_user_id
from app.schemas import NotificationSchema
from app.services.interfaces import INotificationService

router = APIRouter(prefix="/api/notification", tags=["Notification"], dependencies=[Depends(authorize())])


@router.get("", response_model=list[NotificationSchema])
def get_my_notifications(
    user_id: int = Depends(get_current_user_id),
    notification_service: INotificationService = Depends(get_notification_service),
):
    return notification_service.get_my_notifications(user_id)


@router.get("/count", response_model=int)
def get_notification_count(
    user_id: int = Depends(get_current_user_id),
    notification_service: INotificationService = Depends(get_notification_service),
) -> int:
    return notification_service.get_unread_count(user_id)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Not found"}, 401: {"description": "Not your notification"}},
)
def delete_notification(
    id: int,
    user_id: int = Depends(get_current_user_id),
    notification_service: INotificationService = Depends(get_notification_service),
) -> Response:
    notification_service.delete_notification(id, user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
