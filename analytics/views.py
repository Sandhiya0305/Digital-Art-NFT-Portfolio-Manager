from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from users.models import User
from artworks.models import Artwork
from marketplace.models import Listing, Transaction


class AdminAnalyticsAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        # Basic analytics - to be expanded later
        total_users = User.objects.count()
        total_artworks = Artwork.objects.count()
        total_listings = Listing.objects.count()
        active_listings = Listing.objects(is_active=True).count()
        total_transactions = Transaction.objects.count()
        
        return Response({
            'total_users': total_users,
            'total_artworks': total_artworks,
            'total_listings': total_listings,
            'active_listings': active_listings,
            'total_transactions': total_transactions
        })
