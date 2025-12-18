from rest_framework import serializers
from datetime import datetime
from .models import Artwork, ArtworkImage, Bid


class ArtworkImageSerializer(serializers.Serializer):
    original_url = serializers.CharField()
    thumbnail_url = serializers.CharField(required=False, allow_blank=True)
    filename = serializers.CharField()
    size = serializers.IntegerField(required=False)
    uploaded_at = serializers.DateTimeField(read_only=True)


class BidSerializer(serializers.Serializer):
    bid_id = serializers.CharField(read_only=True)
    bidder = serializers.CharField(read_only=True)
    amount = serializers.FloatField(min_value=0)
    timestamp = serializers.DateTimeField(read_only=True)


class OwnershipHistorySerializer(serializers.Serializer):
    owner = serializers.CharField(read_only=True)
    acquired_at = serializers.DateTimeField(read_only=True)
    acquired_from = serializers.CharField(read_only=True)
    sale_amount = serializers.FloatField(read_only=True)


class ArtworkSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    artwork_id = serializers.CharField(read_only=True)
    owner = serializers.CharField(read_only=True)
    creator = serializers.CharField(read_only=True)
    ownership_history = OwnershipHistorySerializer(many=True, read_only=True)
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(max_length=2000, required=False, allow_blank=True)
    images = ArtworkImageSerializer(many=True, read_only=True)
    metadata = serializers.DictField(required=False, allow_null=True)
    is_published = serializers.BooleanField(default=False)
    published_at = serializers.DateTimeField(read_only=True)
    current_bid = serializers.FloatField(required=False, allow_null=True, min_value=0)
    bid_history = BidSerializer(many=True, read_only=True)
    status = serializers.ChoiceField(choices=['available', 'sold'], default='available')
    reserve_price = serializers.FloatField(required=False, allow_null=True, min_value=0)
    auction_end_date = serializers.DateTimeField(required=False, allow_null=True)
    marketplace_description = serializers.CharField(max_length=2000, required=False, allow_blank=True)
    views = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    def to_representation(self, instance):
        """Convert MongoEngine document to dictionary"""
        from mongoengine.errors import DoesNotExist
        
        # Safely get owner info
        try:
            owner_id = str(instance.owner.id) if instance.owner else None
            owner_username = instance.owner.username if instance.owner else None
        except (DoesNotExist, AttributeError):
            owner_id = None
            owner_username = 'Unknown User'
        
        # Safely get creator info
        try:
            creator_id = str(instance.creator.id) if instance.creator else None
            creator_username = instance.creator.username if instance.creator else None
        except (DoesNotExist, AttributeError):
            creator_id = None
            creator_username = 'Unknown User'
        
        return {
            'id': str(instance.id),
            'artwork_id': instance.artwork_id or str(instance.id),
            'owner': owner_id,
            'owner_username': owner_username,
            'creator': creator_id,
            'creator_username': creator_username,
            'ownership_history': self._safe_ownership_history(instance.ownership_history or []),
            'title': instance.title,
            'description': instance.description or '',
            'images': [
                {
                    'original_url': img.original_url,
                    'thumbnail_url': img.thumbnail_url or img.original_url,
                    'filename': img.filename,
                    'size': img.size,
                    'uploaded_at': img.uploaded_at.isoformat() if img.uploaded_at else None
                }
                for img in instance.images
            ],
            'metadata': instance.metadata or {},
            'is_published': instance.is_published,
            'published_at': instance.published_at.isoformat() if instance.published_at else None,
            'current_bid': instance.current_bid,
            'bid_history': self._safe_bid_history(instance.bid_history or []),
            'status': instance.status,
            'reserve_price': instance.reserve_price if hasattr(instance, 'reserve_price') else None,
            'auction_end_date': instance.auction_end_date.isoformat() if hasattr(instance, 'auction_end_date') and instance.auction_end_date else None,
            'marketplace_description': instance.marketplace_description if hasattr(instance, 'marketplace_description') else None,
            'views': instance.views,
            'created_at': instance.created_at.isoformat() if instance.created_at else None,
            'updated_at': instance.updated_at.isoformat() if instance.updated_at else None
        }

    def _safe_ownership_history(self, ownership_history):
        """Safely serialize ownership history with error handling"""
        from mongoengine.errors import DoesNotExist
        result = []
        for oh in ownership_history:
            try:
                owner_id = str(oh.owner.id) if oh.owner else None
                owner_username = oh.owner.username if oh.owner else 'Unknown User'
            except (DoesNotExist, AttributeError):
                owner_id = None
                owner_username = 'Unknown User'
            
            try:
                acquired_from_id = str(oh.acquired_from.id) if oh.acquired_from else None
                acquired_from_username = oh.acquired_from.username if oh.acquired_from else 'Unknown User'
            except (DoesNotExist, AttributeError):
                acquired_from_id = None
                acquired_from_username = 'Unknown User'
            
            result.append({
                'owner': owner_id,
                'owner_username': owner_username,
                'acquired_at': oh.acquired_at.isoformat() if oh.acquired_at else None,
                'acquired_from': acquired_from_id,
                'acquired_from_username': acquired_from_username,
                'sale_amount': oh.sale_amount
            })
        return result
    
    def _safe_bid_history(self, bid_history):
        """Safely serialize bid history with error handling"""
        from mongoengine.errors import DoesNotExist
        result = []
        for bid in bid_history:
            try:
                bidder_id = str(bid.bidder.id) if bid.bidder else None
                bidder_username = bid.bidder.username if bid.bidder else 'Unknown User'
            except (DoesNotExist, AttributeError):
                bidder_id = None
                bidder_username = 'Unknown User'
            
            result.append({
                'bid_id': bid.bid_id if hasattr(bid, 'bid_id') else None,
                'bidder': bidder_id,
                'bidder_username': bidder_username,
                'amount': bid.amount,
                'timestamp': bid.timestamp.isoformat() if bid.timestamp else None
            })
        return result

    def update(self, instance, validated_data):
        instance.title = validated_data.get('title', instance.title)
        instance.description = validated_data.get('description', instance.description)
        instance.is_published = validated_data.get('is_published', instance.is_published)
        instance.metadata = validated_data.get('metadata', instance.metadata)
        instance.status = validated_data.get('status', instance.status)
        
        # Set published_at when publishing
        if instance.is_published and not instance.published_at:
            instance.published_at = datetime.utcnow()
        
        instance.updated_at = datetime.utcnow()
        instance.save()
        return instance
