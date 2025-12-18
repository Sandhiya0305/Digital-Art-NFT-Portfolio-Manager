from mongoengine import Document, StringField, ReferenceField, DateTimeField, BooleanField, DictField
from datetime import datetime
from users.models import User


class Notification(Document):
    """In-app notification model"""
    user = ReferenceField(User, required=True)  # Recipient
    title = StringField(required=True, max_length=200)
    message = StringField(required=True, max_length=1000)  # Increased for payment details
    notification_type = StringField(choices=['bid', 'sale', 'system', 'payment'], default='system')
    related_id = StringField()  # ID of related object (artwork, bid, etc.)
    payment_info = DictField()  # Payment information (order_id, payment_id, amount, etc.)
    is_read = BooleanField(default=False)
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'notifications',
        'indexes': ['user', 'is_read', '-created_at']
    }

    def __str__(self):
        return f"{self.title} - {self.user.username}"
