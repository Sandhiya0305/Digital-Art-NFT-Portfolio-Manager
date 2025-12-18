from mongoengine import Document, StringField, ReferenceField, DateTimeField, FloatField, BooleanField, ListField, EmbeddedDocument, EmbeddedDocumentField
from datetime import datetime
from users.models import User
from artworks.models import Artwork


class Bid(EmbeddedDocument):
    bidder = ReferenceField(User, required=True)
    amount = FloatField(required=True, min_value=0)
    timestamp = DateTimeField(default=datetime.utcnow)


class Listing(Document):
    artwork = ReferenceField(Artwork, required=True, unique=True)
    seller = ReferenceField(User, required=True)
    starting_bid = FloatField(required=True, min_value=0)
    current_bid = FloatField(default=0)
    highest_bidder = ReferenceField(User)
    bids = ListField(EmbeddedDocumentField(Bid))
    is_active = BooleanField(default=True)
    is_sold = BooleanField(default=False)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    sold_at = DateTimeField()

    meta = {
        'collection': 'listings',
        'indexes': ['artwork', 'seller', 'is_active', '-created_at']
    }

    def __str__(self):
        return f"Listing for {self.artwork.title}"


class Transaction(Document):
    listing = ReferenceField(Listing, required=True)
    artwork = ReferenceField(Artwork, required=True)
    seller = ReferenceField(User, required=True)
    buyer = ReferenceField(User, required=True)
    amount = FloatField(required=True, min_value=0)
    transaction_date = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'transactions',
        'indexes': ['seller', 'buyer', 'artwork', '-transaction_date']
    }

    def __str__(self):
        return f"Transaction: {self.artwork.title} - ${self.amount}"


class Sale(Document):
    """Record of artwork sale"""
    artwork = ReferenceField(Artwork, required=True)
    seller = ReferenceField(User, required=True)
    buyer = ReferenceField(User, required=True)
    amount = FloatField(required=True, min_value=0)
    bid_id = StringField()  # Reference to the accepted bid
    timestamp = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'sales',
        'indexes': ['artwork', 'seller', 'buyer', '-timestamp']
    }

    def __str__(self):
        return f"Sale: {self.artwork.title} - ${self.amount}"
