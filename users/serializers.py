from rest_framework import serializers
from datetime import datetime
from .models import User
import re


class UserRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=50, required=False)
    last_name = serializers.CharField(max_length=50, required=False)
    age = serializers.IntegerField(min_value=18)
    bio = serializers.CharField(max_length=500, required=False, allow_blank=True)

    def validate_username(self, value):
        # Normalize and validate username: strip whitespace and disallow spaces/special chars
        cleaned_value = value.strip()
        # Check if username contains only alphanumeric characters and underscores
        if not re.match(r'^[a-zA-Z0-9_]+$', cleaned_value):
            raise serializers.ValidationError("Username can only contain letters, numbers, and underscores (no spaces or special characters)")
        
        if User.objects(username=cleaned_value).first():
            raise serializers.ValidationError("Username already exists")
        return cleaned_value

    def validate_email(self, value):
        if User.objects(email=value).first():
            raise serializers.ValidationError("Email already exists")
        return value

    def create(self, validated_data):
        user = User(**validated_data)
        user.set_password(validated_data['password'])
        user.save()
        # Initialize profile fields
        user.initialize_profile()
        return user


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate_username(self, value):
        """Ensure username matches the same constraints as registration."""
        cleaned_value = value.strip()
        if not re.match(r'^[a-zA-Z0-9_]+$', cleaned_value):
            raise serializers.ValidationError("Username can only contain letters, numbers, and underscores (no spaces or special characters)")
        return cleaned_value


class UserProfileSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user_id = serializers.CharField(read_only=True, source='id')
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    display_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    first_name = serializers.CharField(max_length=50, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=50, required=False, allow_blank=True)
    age = serializers.IntegerField(min_value=18, required=False)
    bio = serializers.CharField(max_length=500, required=False, allow_blank=True)
    profile_photo = serializers.CharField(read_only=True, required=False, allow_blank=True)
    socials = serializers.DictField(required=False, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    def validate_age(self, value):
        """Ensure age cannot be lowered below 18"""
        if self.instance and value < 18:
            raise serializers.ValidationError("Age cannot be below 18")
        if self.instance and value < self.instance.age:
            raise serializers.ValidationError("Age cannot be decreased")
        return value

    def to_representation(self, instance):
        """Convert MongoEngine document to dictionary"""
        return {
            'id': str(instance.id),
            'user_id': str(instance.id),
            'username': instance.username,
            'email': instance.email,
            'display_name': instance.display_name or instance.username,
            'first_name': instance.first_name or '',
            'last_name': instance.last_name or '',
            'age': instance.age,
            'bio': instance.bio or '',
            'profile_photo': instance.profile_photo or '',
            'socials': instance.socials or {},
            'created_at': instance.created_at.isoformat() if instance.created_at else None,
            'updated_at': instance.updated_at.isoformat() if instance.updated_at else None
        }

    def update(self, instance, validated_data):
        instance.display_name = validated_data.get('display_name', instance.display_name)
        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.bio = validated_data.get('bio', instance.bio)
        
        # Handle age update with validation
        if 'age' in validated_data:
            new_age = validated_data['age']
            if new_age >= instance.age and new_age >= 18:
                instance.age = new_age
        
        # Handle socials update
        if 'socials' in validated_data:
            instance.socials = validated_data['socials'] or {}
        
        instance.updated_at = datetime.utcnow()
        instance.save()
        return instance
