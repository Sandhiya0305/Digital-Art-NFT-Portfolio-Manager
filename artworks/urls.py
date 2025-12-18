from django.urls import path
from .views import (
    ArtworkListCreateAPIView, 
    ArtworkDetailAPIView, 
    PublicArtworkListAPIView,
    PublishArtworkAPIView,
    PlaceBidAPIView,
    SellArtworkAPIView,
    PaymentProcessAPIView,
    PaymentMethodsAPIView,
    artwork_new_view,
    artwork_gallery_view,
    artwork_detail_view,
    artwork_publish_view,
    artwork_bid_view
)

urlpatterns = [
    # API endpoints
    path('', ArtworkListCreateAPIView.as_view(), name='artwork-list-create'),
    path('<str:artwork_id>/', ArtworkDetailAPIView.as_view(), name='artwork-detail'),
    path('<str:artwork_id>/publish/', PublishArtworkAPIView.as_view(), name='artwork-publish'),
    path('<str:artwork_id>/bid/', PlaceBidAPIView.as_view(), name='artwork-bid'),
    path('<str:artwork_id>/sell/', SellArtworkAPIView.as_view(), name='artwork-sell'),
    path('public/list/', PublicArtworkListAPIView.as_view(), name='public-artwork-list'),
    # Payment endpoints
    path('payments/methods/', PaymentMethodsAPIView.as_view(), name='payment-methods'),
    path('payments/<str:payment_id>/process/', PaymentProcessAPIView.as_view(), name='payment-process'),
]

# Template URLs (will be included in main urls.py)
template_urlpatterns = [
    path('artworks/new/', artwork_new_view, name='artwork-new'),
    path('profile/artworks/', artwork_gallery_view, name='artwork-gallery'),
    path('artworks/<str:artwork_id>/', artwork_detail_view, name='artwork-detail-view'),
    path('artworks/<str:artwork_id>/publish/', artwork_publish_view, name='artwork-publish-view'),
    path('artworks/<str:artwork_id>/bid/', artwork_bid_view, name='artwork-bid-view'),
]
