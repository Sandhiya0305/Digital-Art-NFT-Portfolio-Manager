from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .health import health_check
from .views import home_view
from users.views import register_view, login_view, profile_view
from users.views_notifications import notification_list_view
from artworks.views import artwork_new_view, artwork_gallery_view, artwork_detail_view, artwork_publish_view, artwork_bid_view
from marketplace.views import marketplace_view

urlpatterns = [
    path('', home_view, name='home'),
    path('health/', health_check, name='health-check'),
    path('admin/', admin.site.urls),
    path('adminpanel/', include('adminpanel.urls')),
    path('api/users/', include('users.urls')),
    path('api/artworks/', include('artworks.urls')),
    path('api/marketplace/', include('marketplace.urls')),
    path('api/analytics/', include('analytics.urls')),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('profile/', profile_view, name='profile'),
    path('notifications/', notification_list_view, name='notifications'),
    path('marketplace/', marketplace_view, name='marketplace'),
    path('artworks/new/', artwork_new_view, name='artwork-new'),
    path('profile/artworks/', artwork_gallery_view, name='artwork-gallery'),
    path('artworks/<str:artwork_id>/publish/', artwork_publish_view, name='artwork-publish-view'),
    path('artworks/<str:artwork_id>/bid/', artwork_bid_view, name='artwork-bid-view'),
    path('artworks/<str:artwork_id>/', artwork_detail_view, name='artwork-detail-view'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
