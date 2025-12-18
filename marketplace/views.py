from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import render
from .models import Listing, Transaction, Bid
from artworks.models import Artwork
from artworks.serializers import ArtworkSerializer
from users.models import User
from .serializers import ListingSerializer, BidSerializer
from datetime import datetime


class ListingListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        listings = Listing.objects(is_active=True).order_by('-created_at')
        serializer = ListingSerializer(listings, many=True)
        return Response(serializer.data)

    def post(self, request):
        user_id = request.auth.payload.get('user_id')
        user = User.objects(id=user_id).first()
        
        artwork_id = request.data.get('artwork_id')
        artwork = Artwork.objects(id=artwork_id, owner=user_id).first()
        
        if not artwork:
            return Response({'error': 'Artwork not found or not owned by you'}, status=status.HTTP_404_NOT_FOUND)
        
        if not artwork.is_published:
            return Response({'error': 'Artwork must be published before listing'}, status=status.HTTP_400_BAD_REQUEST)
        
        existing_listing = Listing.objects(artwork=artwork, is_active=True).first()
        if existing_listing:
            return Response({'error': 'Artwork already listed'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ListingSerializer(data=request.data)
        if serializer.is_valid():
            listing = serializer.save(artwork=artwork, seller=user, current_bid=serializer.validated_data['starting_bid'])
            return Response(ListingSerializer(listing).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ListingDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, listing_id):
        listing = Listing.objects(id=listing_id).first()
        if not listing:
            return Response({'error': 'Listing not found'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ListingSerializer(listing)
        return Response(serializer.data)


class PlaceBidAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, listing_id):
        user_id = request.auth.payload.get('user_id')
        user = User.objects(id=user_id).first()
        
        listing = Listing.objects(id=listing_id, is_active=True).first()
        if not listing:
            return Response({'error': 'Listing not found or inactive'}, status=status.HTTP_404_NOT_FOUND)
        
        if str(listing.seller.id) == user_id:
            return Response({'error': 'Cannot bid on your own listing'}, status=status.HTTP_400_BAD_REQUEST)
        
        bid_amount = request.data.get('amount')
        if not bid_amount or float(bid_amount) <= listing.current_bid:
            return Response({'error': f'Bid must be higher than current bid of ${listing.current_bid}'}, status=status.HTTP_400_BAD_REQUEST)
        
        bid = Bid(bidder=user, amount=float(bid_amount))
        listing.bids.append(bid)
        listing.current_bid = float(bid_amount)
        listing.highest_bidder = user
        listing.updated_at = datetime.utcnow()
        listing.save()
        
        return Response({
            'message': 'Bid placed successfully',
            'listing': ListingSerializer(listing).data
        })


class AcceptBidAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, listing_id):
        user_id = request.auth.payload.get('user_id')
        
        listing = Listing.objects(id=listing_id, seller=user_id, is_active=True).first()
        if not listing:
            return Response({'error': 'Listing not found or unauthorized'}, status=status.HTTP_404_NOT_FOUND)
        
        if not listing.highest_bidder:
            return Response({'error': 'No bids to accept'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Transfer ownership
        artwork = listing.artwork
        artwork.owner = listing.highest_bidder
        artwork.save()
        
        # Create transaction
        transaction = Transaction(
            listing=listing,
            artwork=artwork,
            seller=listing.seller,
            buyer=listing.highest_bidder,
            amount=listing.current_bid
        )
        transaction.save()
        
        # Close listing
        listing.is_active = False
        listing.is_sold = True
        listing.sold_at = datetime.utcnow()
        listing.save()
        
        return Response({
            'message': 'Bid accepted and ownership transferred',
            'transaction_id': str(transaction.id)
        })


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
