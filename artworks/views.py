from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import render
from .models import Artwork, ArtworkImage
from users.models import User
from .serializers import ArtworkSerializer
from datetime import datetime
import os
from django.conf import settings
from PIL import Image
import io


class ArtworkListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """List artworks - filter by owner=me for user's own artworks"""
        user = request.user
        owner_filter = request.query_params.get('owner')
        
        if owner_filter == 'me':
            artworks = Artwork.objects(owner=user).order_by('-created_at')
        else:
            # List all published artworks
            artworks = Artwork.objects(is_published=True).order_by('-published_at')
        
        serializer = ArtworkSerializer(artworks, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Create new artwork with multiple images"""
        user = request.user
        
        # Get form data
        title = request.data.get('title')
        description = request.data.get('description', '')
        metadata_str = request.data.get('metadata', '{}')
        
        # Parse metadata if it's a string
        import json
        try:
            if isinstance(metadata_str, str):
                metadata = json.loads(metadata_str) if metadata_str else {}
            else:
                metadata = metadata_str or {}
        except json.JSONDecodeError:
            metadata = {}
        
        if not title:
            return Response({'error': 'Title is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Get uploaded images
        images = request.FILES.getlist('images')
        if not images:
            return Response({'error': 'At least one image is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate and process images
        artwork_images = []
        for img_file in images:
            # Validate file type
            allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
            if img_file.content_type not in allowed_types:
                return Response({
                    'error': f'Invalid file type for {img_file.name}. Only JPEG, PNG, GIF, and WebP are allowed'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Validate file size (max 10MB per image)
            if img_file.size > 10 * 1024 * 1024:
                return Response({
                    'error': f'File {img_file.name} is too large. Maximum size is 10MB'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Save original image
            artwork_dir = os.path.join(settings.MEDIA_ROOT, 'artworks')
            os.makedirs(artwork_dir, exist_ok=True)
            
            ext = os.path.splitext(img_file.name)[1]
            filename = f"{user.id}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}{ext}"
            filepath = os.path.join(artwork_dir, filename)
            
            with open(filepath, 'wb+') as destination:
                for chunk in img_file.chunks():
                    destination.write(chunk)
            
            original_url = f"/media/artworks/{filename}"
            
            # Generate thumbnail
            thumbnail_url = self.generate_thumbnail(filepath, filename)
            
            # Create ArtworkImage object
            artwork_image = ArtworkImage(
                original_url=original_url,
                thumbnail_url=thumbnail_url,
                filename=filename,
                size=img_file.size
            )
            artwork_images.append(artwork_image)
        
        # Create artwork
        try:
            artwork = Artwork(
                title=title,
                description=description,
                images=artwork_images,
                metadata=metadata,
                creator=user,
                owner=user
            )
            artwork.save()
            
            serializer = ArtworkSerializer(artwork)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            # Clean up uploaded images if artwork creation fails
            for img in artwork_images:
                try:
                    original_path = os.path.join(settings.MEDIA_ROOT, img.original_url.lstrip('/media/'))
                    if os.path.exists(original_path):
                        os.remove(original_path)
                    if img.thumbnail_url:
                        thumb_path = os.path.join(settings.MEDIA_ROOT, img.thumbnail_url.lstrip('/media/'))
                        if os.path.exists(thumb_path):
                            os.remove(thumb_path)
                except:
                    pass
            
            return Response({
                'error': f'Failed to create artwork: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def generate_thumbnail(self, original_path, original_filename):
        """Generate thumbnail for artwork image"""
        try:
            # Open image
            img = Image.open(original_path)
            
            # Convert RGBA to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            # Create thumbnail (300x300)
            img.thumbnail((300, 300), Image.Resampling.LANCZOS)
            
            # Save thumbnail
            thumb_dir = os.path.join(settings.MEDIA_ROOT, 'artworks', 'thumbnails')
            os.makedirs(thumb_dir, exist_ok=True)
            
            thumb_filename = f"thumb_{original_filename}"
            thumb_path = os.path.join(thumb_dir, thumb_filename)
            
            img.save(thumb_path, 'JPEG', quality=85)
            
            return f"/media/artworks/thumbnails/{thumb_filename}"
        except Exception as e:
            print(f"Error generating thumbnail: {e}")
            return None


class ArtworkDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, artwork_id):
        """Get artwork details"""
        artwork = Artwork.objects(id=artwork_id).first()
        if not artwork:
            return Response({'error': 'Artwork not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Increment views only if viewer is not the owner
        user = request.user
        if str(artwork.owner.id) != str(user.id):
            artwork.views += 1
            artwork.save()
        
        serializer = ArtworkSerializer(artwork)
        return Response(serializer.data)

    def put(self, request, artwork_id):
        """Update artwork (owner only)"""
        user = request.user
        artwork = Artwork.objects(id=artwork_id, owner=user).first()
        
        if not artwork:
            return Response({
                'error': 'Artwork not found or you do not have permission to edit it'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ArtworkSerializer(artwork, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, artwork_id):
        """Delete artwork (owner only)"""
        user = request.user
        artwork = Artwork.objects(id=artwork_id, owner=user).first()
        
        if not artwork:
            return Response({
                'error': 'Artwork not found or you do not have permission to delete it'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Delete image files
        for img in artwork.images:
            try:
                original_path = os.path.join(settings.MEDIA_ROOT, img.original_url.lstrip('/media/'))
                if os.path.exists(original_path):
                    os.remove(original_path)
                
                if img.thumbnail_url:
                    thumb_path = os.path.join(settings.MEDIA_ROOT, img.thumbnail_url.lstrip('/media/'))
                    if os.path.exists(thumb_path):
                        os.remove(thumb_path)
            except Exception as e:
                print(f"Error deleting image files: {e}")
        
        artwork.delete()
        return Response({'message': 'Artwork deleted successfully'}, status=status.HTTP_204_NO_CONTENT)


class PublicArtworkListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        """List all published artworks"""
        artworks = Artwork.objects(is_published=True).order_by('-published_at')
        serializer = ArtworkSerializer(artworks, many=True)
        return Response(serializer.data)


class PublishArtworkAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, artwork_id):
        """Publish artwork to marketplace with starting bid"""
        from datetime import timedelta
        
        user = request.user
        artwork = Artwork.objects(id=artwork_id, owner=user).first()
        
        if not artwork:
            return Response({
                'error': 'Artwork not found or you do not have permission to publish it'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check if already published
        if artwork.is_published:
            return Response({
                'error': 'Artwork is already published'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get starting bid amount
        starting_amount = request.data.get('starting_amount')
        if starting_amount is None:
            return Response({
                'error': 'starting_amount is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            starting_amount = float(starting_amount)
            if starting_amount < 0:
                return Response({
                    'error': 'starting_amount must be a positive number'
                }, status=status.HTTP_400_BAD_REQUEST)
        except (ValueError, TypeError):
            return Response({
                'error': 'starting_amount must be a valid number'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get optional fields
        reserve_price = request.data.get('reserve_price')
        auction_duration_days = request.data.get('auction_duration_days')
        marketplace_description = request.data.get('marketplace_description')
        
        # Validate reserve price
        if reserve_price:
            try:
                reserve_price = float(reserve_price)
                if reserve_price < starting_amount:
                    return Response({
                        'error': 'reserve_price must be greater than or equal to starting_amount'
                    }, status=status.HTTP_400_BAD_REQUEST)
            except (ValueError, TypeError):
                return Response({
                    'error': 'reserve_price must be a valid number'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate auction end date
        auction_end_date = None
        if auction_duration_days:
            try:
                days = int(auction_duration_days)
                if days > 0:
                    auction_end_date = datetime.utcnow() + timedelta(days=days)
            except (ValueError, TypeError):
                pass
        
        # Publish artwork
        artwork.is_published = True
        artwork.published_at = datetime.utcnow()
        artwork.current_bid = starting_amount
        artwork.status = 'available'
        artwork.updated_at = datetime.utcnow()
        
        if reserve_price:
            artwork.reserve_price = reserve_price
        if auction_end_date:
            artwork.auction_end_date = auction_end_date
        if marketplace_description:
            artwork.marketplace_description = marketplace_description
        
        artwork.save()
        
        serializer = ArtworkSerializer(artwork)
        return Response({
            'message': 'Artwork published to marketplace successfully',
            'artwork': serializer.data
        }, status=status.HTTP_200_OK)


class PlaceBidAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, artwork_id):
        """Place a bid on an artwork"""
        from .models import Bid
        from users.models_notification import Notification
        import uuid
        
        user = request.user
        artwork = Artwork.objects(id=artwork_id).first()
        
        if not artwork:
            return Response({
                'error': 'Artwork not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Validate artwork is published and available
        if not artwork.is_published:
            return Response({
                'error': 'This artwork is not published to the marketplace'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if artwork.status != 'available':
            return Response({
                'error': 'This artwork is no longer available for bidding'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Cannot bid on own artwork
        if str(artwork.owner.id) == str(user.id):
            return Response({
                'error': 'You cannot bid on your own artwork'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get bid amount
        amount = request.data.get('amount')
        if amount is None:
            return Response({
                'error': 'amount is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            return Response({
                'error': 'amount must be a valid number'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate bid amount is greater than current bid
        if amount <= artwork.current_bid:
            return Response({
                'error': f'Bid amount must be greater than current bid of ${artwork.current_bid:.2f}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create bid object with unique ID
        bid = Bid(
            bid_id=str(uuid.uuid4()),
            bidder=user,
            amount=amount,
            timestamp=datetime.utcnow()
        )
        
        # Add to bid history
        if not artwork.bid_history:
            artwork.bid_history = []
        artwork.bid_history.append(bid)
        
        # Update current bid and bidder
        artwork.current_bid = amount
        artwork.updated_at = datetime.utcnow()
        artwork.save()
        
        # Create notification for artwork owner
        try:
            notification = Notification(
                user=artwork.owner,
                title='New Bid on Your Artwork',
                message=f'{user.username} placed a bid of ${amount:.2f} on "{artwork.title}"',
                notification_type='bid',
                related_id=str(artwork.id)
            )
            notification.save()
        except Exception as e:
            print(f"Error creating notification: {e}")
        
        serializer = ArtworkSerializer(artwork)
        return Response({
            'message': 'Bid placed successfully',
            'artwork': serializer.data,
            'bid': {
                'bid_id': bid.bid_id,
                'bidder': user.username,
                'amount': amount,
                'timestamp': bid.timestamp.isoformat()
            }
        }, status=status.HTTP_200_OK)


class SellArtworkAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, artwork_id):
        """Accept a bid and sell the artwork"""
        from .models import OwnershipHistory
        from marketplace.models import Sale
        from users.models_notification import Notification
        
        user = request.user
        artwork = Artwork.objects(id=artwork_id, owner=user).first()
        
        if not artwork:
            return Response({
                'error': 'Artwork not found or you do not have permission to sell it'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Validate artwork is published and available
        if not artwork.is_published:
            return Response({
                'error': 'This artwork is not published to the marketplace'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if artwork.status != 'available':
            return Response({
                'error': 'This artwork is already sold'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get bid_id from request
        bid_id = request.data.get('bid_id')
        if not bid_id:
            return Response({
                'error': 'bid_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Find the bid in bid_history
        selected_bid = None
        if artwork.bid_history:
            for bid in artwork.bid_history:
                if bid.bid_id == bid_id:
                    selected_bid = bid
                    break
        
        if not selected_bid:
            return Response({
                'error': 'Bid not found. Please select a valid bid.'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check reserve price if set
        if artwork.reserve_price and selected_bid.amount < artwork.reserve_price:
            return Response({
                'error': f'Selected bid (${selected_bid.amount:.2f}) is below reserve price (${artwork.reserve_price:.2f})'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        buyer = selected_bid.bidder
        seller = artwork.owner
        sale_amount = selected_bid.amount
        
        # Create ownership history entry
        ownership_entry = OwnershipHistory(
            owner=buyer,
            acquired_at=datetime.utcnow(),
            acquired_from=seller,
            sale_amount=sale_amount
        )
        
        if not artwork.ownership_history:
            artwork.ownership_history = []
        artwork.ownership_history.append(ownership_entry)
        
        # Transfer ownership
        previous_owner = artwork.owner
        artwork.owner = buyer
        artwork.status = 'sold'
        artwork.is_published = False  # Remove from marketplace
        artwork.updated_at = datetime.utcnow()
        artwork.save()
        
        # Create Sale record
        try:
            sale = Sale(
                artwork=artwork,
                seller=seller,
                buyer=buyer,
                amount=sale_amount,
                bid_id=bid_id,
                timestamp=datetime.utcnow()
            )
            sale.save()
        except Exception as e:
            print(f"Error creating sale record: {e}")
        
        # Generate payment order for buyer
        from .payment_service import PaymentService
        payment_service = PaymentService()
        payment_order = payment_service.create_payment_order(
            amount=sale_amount,
            currency='USD',
            artwork_id=str(artwork.id),
            buyer_id=str(buyer.id)
        )
        
        # Format payment notification message
        payment_message = payment_service.format_payment_notification(
            payment_order, 
            artwork.title
        )
        
        # Create notification for buyer with payment information
        try:
            notification = Notification(
                user=buyer,
                title='Congratulations! You Won the Artwork',
                message=payment_message,
                notification_type='payment',
                related_id=str(artwork.id),
                payment_info=payment_order
            )
            notification.save()
        except Exception as e:
            print(f"Error creating buyer notification: {e}")
        
        # Create notification for seller
        try:
            notification = Notification(
                user=seller,
                title='Artwork Sold Successfully',
                message=f'You have sold "{artwork.title}" to {buyer.username} for ${sale_amount:.2f}',
                notification_type='sale',
                related_id=str(artwork.id)
            )
            notification.save()
        except Exception as e:
            print(f"Error creating seller notification: {e}")
        
        serializer = ArtworkSerializer(artwork)
        return Response({
            'message': 'Artwork sold successfully',
            'artwork': serializer.data,
            'sale': {
                'seller': seller.username,
                'buyer': buyer.username,
                'amount': sale_amount,
                'timestamp': datetime.utcnow().isoformat()
            },
            'payment_order': payment_order
        }, status=status.HTTP_200_OK)


class PaymentProcessAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, payment_id):
        """Simulate payment processing"""
        from .payment_service import PaymentService
        from users.models_notification import Notification
        
        payment_service = PaymentService()
        payment_method = request.data.get('payment_method', 'razorpay')
        
        # Simulate payment processing
        payment_result = payment_service.simulate_payment_processing(
            payment_id=payment_id,
            payment_method=payment_method
        )
        
        # Update notification payment_info if notification exists
        try:
            user = request.user
            notifications = Notification.objects(user=user, notification_type='payment')
            for notification in notifications:
                if (notification.payment_info and 
                    notification.payment_info.get('payment_id') == payment_id):
                    # Update payment status in notification
                    notification.payment_info['status'] = 'success'
                    notification.payment_info['transaction_id'] = payment_result.get('transaction_id')
                    notification.payment_info['processed_at'] = payment_result.get('processed_at')
                    notification.save()
                    break
        except Exception as e:
            print(f"Error updating notification payment status: {e}")
        
        return Response({
            'message': 'Payment processed successfully',
            'payment': payment_result
        }, status=status.HTTP_200_OK)


class PaymentMethodsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get available payment methods"""
        from .payment_service import PaymentService
        
        payment_service = PaymentService()
        methods = payment_service.get_payment_methods()
        
        return Response({
            'payment_methods': methods
        }, status=status.HTTP_200_OK)


# Template views
def artwork_new_view(request):
    """Upload new artwork form"""
    return render(request, 'artworks/new.html')


def artwork_gallery_view(request):
    """User's artwork gallery"""
    return render(request, 'artworks/gallery.html')


def artwork_detail_view(request, artwork_id):
    """Artwork detail page"""
    return render(request, 'artworks/detail.html', {'artwork_id': artwork_id})


def artwork_publish_view(request, artwork_id):
    """Publish artwork to marketplace page"""
    return render(request, 'artworks/publish.html', {'artwork_id': artwork_id})


def artwork_bid_view(request, artwork_id):
    """Place bid on artwork page"""
    return render(request, 'artworks/bid.html', {'artwork_id': artwork_id})
