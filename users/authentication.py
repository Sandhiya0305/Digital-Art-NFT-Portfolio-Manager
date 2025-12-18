from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from .models import User


class MongoJWTAuthentication(JWTAuthentication):
    """
    Custom JWT authentication that works with MongoEngine User model
    """
    
    def get_user(self, validated_token):
        """
        Attempts to find and return a user using the given validated token.
        """
        try:
            user_id = validated_token.get('user_id')
        except KeyError:
            raise InvalidToken('Token contained no recognizable user identification')
        
        try:
            user = User.objects(id=user_id).first()
        except Exception as e:
            raise InvalidToken(f'User not found: {str(e)}')
        
        if user is None:
            raise InvalidToken('User not found')
        
        if not user.is_active:
            raise InvalidToken('User is inactive')
        
        return user
