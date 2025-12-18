from django.urls import path
from .views import (
    ListingListCreateAPIView, 
    ListingDetailAPIView, 
    PlaceBidAPIView, 
    AcceptBidAPIView,
    MarketplaceAPIView,
    marketplace_view
)

urlpatterns = [
    path('', MarketplaceAPIView.as_view(), name='marketplace-list'),
    path('listings/', ListingListCreateAPIView.as_view(), name='listing-list-create'),
    path('listings/<str:listing_id>/', ListingDetailAPIView.as_view(), name='listing-detail'),
    path('listings/<str:listing_id>/bid/', PlaceBidAPIView.as_view(), name='place-bid'),
    path('listings/<str:listing_id>/accept/', AcceptBidAPIView.as_view(), name='accept-bid'),
]
