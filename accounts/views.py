from rest_framework import generics, permissions
from rest_framework.throttling import ScopedRateThrottle

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView
)

from .serializers import RegisterSerializer


# User Registration API
class RegisterView(generics.CreateAPIView):

    serializer_class = RegisterSerializer

    permission_classes = [permissions.AllowAny]

    authentication_classes = []


# User Login API
class LoginView(TokenObtainPairView):

    permission_classes = [permissions.AllowAny]

    authentication_classes = []

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "auth"


# JWT Refresh Token API
class RefreshTokenView(TokenRefreshView):

    permission_classes = [permissions.AllowAny]

    authentication_classes = []

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = "auth"