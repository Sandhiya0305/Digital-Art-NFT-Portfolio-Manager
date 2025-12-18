from mongoengine import (
    Document, StringField, ReferenceField, DateTimeField, 
    BooleanField, IntField, ListField, EmbeddedDocument, 
    EmbeddedDocumentField, DictField, FloatField
)
from datetime import datetime
from users.models import User


class ArtworkImage(EmbeddedDocument):
    """Embedded document for artwork images"""
    original_url = StringField(required=True)
    thumbnail_url = StringField()
    filename = StringField(required=True)
    size = IntField()  # File size in bytes
    uploaded_at = DateTimeField(default=datetime.utcnow)


class Bid(EmbeddedDocument):
    """Embedded document for bid history"""
    bid_id = StringField()  # Unique identifier for the bid
    bidder = ReferenceField(User, required=True)
    amount = FloatField(required=True, min_value=0)
    timestamp = DateTimeField(default=datetime.utcnow)


class OwnershipHistory(EmbeddedDocument):
    """Embedded document for ownership audit trail"""
    owner = ReferenceField(User, required=True)
    acquired_at = DateTimeField(default=datetime.utcnow)
    acquired_from = ReferenceField(User)  # Previous owner
    sale_amount = FloatField(min_value=0)  # Amount paid for transfer


class Artwork(Document):
    # Identification
    artwork_id = StringField()  # Will be set to str(id) after save
    
    # Ownership
    owner = ReferenceField(User, required=True)  # Current owner
    creator = ReferenceField(User, required=True)  # Original creator
    ownership_history = ListField(EmbeddedDocumentField(OwnershipHistory))  # Audit trail
    
    # Basic Info
    title = StringField(required=True, max_length=200)
    description = StringField(max_length=2000)
    
    # Images (support multiple)
    images = ListField(EmbeddedDocumentField(ArtworkImage), required=True)
    
    # Metadata
    metadata = DictField()  # tags, category, etc.
    
    # Publishing
    is_published = BooleanField(default=False)
    published_at = DateTimeField()
    
    # Marketplace
    current_bid = FloatField(min_value=0)
    bid_history = ListField(EmbeddedDocumentField(Bid))
    status = StringField(choices=['available', 'sold'], default='available')
    reserve_price = FloatField(min_value=0)  # Minimum sale price
    auction_end_date = DateTimeField()  # When auction ends
    marketplace_description = StringField(max_length=2000)  # Additional marketplace info
    
    # Stats
    views = IntField(default=0)
    
    # Timestamps
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'artworks',
        'indexes': [
            'owner',
            'creator',
            'is_published',
            'status',
            '-created_at',
            '-published_at'
        ]
    }

    def save(self, *args, **kwargs):
        """Override save to set artwork_id"""
        result = super().save(*args, **kwargs)
        if not self.artwork_id:
            self.artwork_id = str(self.id)
            super().save()
        return result

    def __str__(self):
        return self.title
