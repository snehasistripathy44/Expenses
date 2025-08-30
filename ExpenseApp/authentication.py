import jwt
from django.conf import settings
from django.contrib.auth.models import User
from rest_framework import authentication, exceptions
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework.authentication import BaseAuthentication
from .serializers import UserSerializer


class CustomAuthentication(BaseAuthentication):

    def authenticate(self, request):
        """
        Custom authentication using JWT token from headers.
        """
        
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            raise exceptions.AuthenticationFailed("No token provided.")
        
        
        # Expect header format: "Bearer <token>"
        try:
            prefix, token = auth_header.split()
            if prefix.lower() != "bearer":
                return None
        except ValueError:
            raise exceptions.AuthenticationFailed("Invalid authorization header format.")

        try:
            # Validate the token
            decoded_token = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=["HS256"]  # Must match your signing algorithm
            )
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed("Token has expired.")
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed("Invalid token.")

        # Get user id from token
        user_id = decoded_token.get("user_id")
        if not user_id:
            raise exceptions.AuthenticationFailed("Invalid payload.")

        try:
            user = User.objects.get(id=user_id)
            usersiri = UserSerializer(user)
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed("User not found.")

        return (usersiri.data, None)
