from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.shortcuts import render
from artworks.models import Artwork
from artworks.serializers import ArtworkSerializer


class MarketplaceAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        """List all published and available artworks in marketplace"""
        # Get published artworks that are available (not sold)
        artworks = Artwork.objects(
            is_published=True,
            status='available'
        ).order_by('-published_at')
        
        serializer = ArtworkSerializer(artworks, many=True)
        return Response(serializer.data)


def marketplace_view(request):
    """Marketplace template view"""
    return render(request, 'marketplace/marketplace.html')
