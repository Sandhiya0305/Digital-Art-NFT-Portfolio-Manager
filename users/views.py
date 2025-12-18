from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import render
from .models import User
from .serializers import UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken()
            refresh['user_id'] = str(user.id)
            refresh['username'] = user.username
            
            return Response({
                'message': 'User registered successfully',
                'user': {
                    'id': str(user.id),
                    'username': user.username,
                    'email': user.email
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token)
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            
            # Try case-insensitive username lookup first (MongoEngine doesn't support __iexact, so we'll try both)
            # First try exact match (case-sensitive)
            user = User.objects(username=username).first()
            
            # If not found, try case-insensitive by checking all users
            if not user:
                all_users = User.objects.all()
                for u in all_users:
                    if u.username.lower() == username.lower():
                        user = u
                        break
            
            if not user:
                return Response({
                    'error': 'Invalid credentials',
                    'detail': 'User not found. Please check your username.'
                }, status=status.HTTP_401_UNAUTHORIZED)
            
            # Check if user is active
            if not user.is_active:
                return Response({
                    'error': 'Account disabled',
                    'detail': 'Your account has been deactivated. Please contact support.'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # Check password
            if not user.check_password(password):
                return Response({
                    'error': 'Invalid credentials',
                    'detail': 'Incorrect password'
                }, status=status.HTTP_401_UNAUTHORIZED)
            
            # Login successful - generate tokens
            refresh = RefreshToken()
            refresh['user_id'] = str(user.id)
            refresh['username'] = user.username
            
            return Response({
                'message': 'Login successful',
                'user': {
                    'id': str(user.id),
                    'username': user.username,
                    'email': user.email
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token)
                }
            }, status=status.HTTP_200_OK)
        
        # Serializer validation failed
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # request.user is now the MongoEngine User object from our custom authentication
        user = request.user
        if not user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Initialize profile if it hasn't been initialized yet (for existing users)
        if not user.display_name or user.socials is None:
            user.initialize_profile()
        
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)

    def put(self, request):
        # request.user is now the MongoEngine User object from our custom authentication
        user = request.user
        if not user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UploadProfilePhotoAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if not user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        photo_file = request.FILES.get('profile_photo')
        if not photo_file:
            return Response({'error': 'No profile photo file provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate file type
        allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
        if photo_file.content_type not in allowed_types:
            return Response({'error': 'Invalid file type. Only JPEG, PNG, GIF, and WebP are allowed'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Validate file size (max 5MB)
        if photo_file.size > 5 * 1024 * 1024:
            return Response({'error': 'File too large. Maximum size is 5MB'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Save file
        import os
        from django.conf import settings
        from datetime import datetime
        
        # Create media/profile_photos directory if it doesn't exist
        photo_dir = os.path.join(settings.MEDIA_ROOT, 'profile_photos')
        os.makedirs(photo_dir, exist_ok=True)
        
        # Generate unique filename
        ext = os.path.splitext(photo_file.name)[1]
        filename = f"{user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
        filepath = os.path.join(photo_dir, filename)
        
        # Save the file
        with open(filepath, 'wb+') as destination:
            for chunk in photo_file.chunks():
                destination.write(chunk)
        
        # Update user profile_photo URL
        photo_url = f"/media/profile_photos/{filename}"
        user.profile_photo = photo_url
        user.updated_at = datetime.utcnow()
        user.save()
        
        serializer = UserProfileSerializer(user)
        return Response({
            'message': 'Profile photo uploaded successfully',
            'profile_photo': photo_url,
            'user': serializer.data
        }, status=status.HTTP_200_OK)


# Template views
def register_view(request):
    return render(request, 'users/register.html')


def login_view(request):
    return render(request, 'users/login.html')


def profile_view(request):
    return render(request, 'users/profile.html')
