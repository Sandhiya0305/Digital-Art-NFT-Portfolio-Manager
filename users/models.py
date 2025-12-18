from mongoengine import Document, StringField, EmailField, IntField, DateTimeField, BooleanField, DictField, ListField, ValidationError
from datetime import datetime
from django.contrib.auth.hashers import make_password, check_password
import re


class User(Document):
    # Authentication fields
    username = StringField(required=True, unique=True, max_length=50)
    email = EmailField(required=True, unique=True)
    password = StringField(required=True)
    
    # Profile fields
    display_name = StringField(max_length=100)
    first_name = StringField(max_length=50)
    last_name = StringField(max_length=50)
    age = IntField(required=True, min_value=18)
    bio = StringField(max_length=500)
    profile_photo = StringField()  # URL to uploaded photo
    socials = DictField()  # Dictionary of social media links: {"twitter": "url", "instagram": "url"}
    
    # System fields
    is_active = BooleanField(default=True)
    is_staff = BooleanField(default=False)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'users',
        'indexes': ['username', 'email']
    }

    def clean(self):
        # Validate username format
        if self.username and not re.match(r'^[a-zA-Z0-9_]+$', self.username):
            raise ValidationError('Username can only contain letters, numbers, and underscores (no spaces or special characters)')

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    @property
    def is_authenticated(self):
        """Always return True for authenticated users"""
        return True

    @property
    def is_anonymous(self):
        """Always return False for authenticated users"""
        return False
    
    def initialize_profile(self):
        """Initialize profile fields with default values after registration"""
        if not self.display_name:
            self.display_name = self.username
        if not self.socials:
            self.socials = {}
        if not self.bio:
            self.bio = ""
        self.save()

    def __str__(self):
        return self.username
