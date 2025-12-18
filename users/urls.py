from django.urls import path
from .views import RegisterAPIView, LoginAPIView, ProfileAPIView, UploadProfilePhotoAPIView
from .views_notifications import NotificationListAPIView, MarkNotificationReadAPIView

urlpatterns = [
    path('register/', RegisterAPIView.as_view(), name='api-register'),
    path('login/', LoginAPIView.as_view(), name='api-login'),
    path('profile/', ProfileAPIView.as_view(), name='api-profile'),
    path('profile/edit/', ProfileAPIView.as_view(), name='api-profile-edit'),
    path('profile/photo/', UploadProfilePhotoAPIView.as_view(), name='api-upload-profile-photo'),
    path('notifications/', NotificationListAPIView.as_view(), name='api-notifications'),
    path('notifications/<str:notification_id>/read/', MarkNotificationReadAPIView.as_view(), name='api-notification-read'),
]
