"""
FILE: users/urls.py
PURPOSE: The auth endpoints: register / login / refresh / me / change-password / delete-account.
         Login and token refresh are handled by the JWT library.
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import ChangePasswordView, DeleteAccountView, MeView, RegisterView

urlpatterns = [
    path("register", RegisterView.as_view()),
    path("login", TokenObtainPairView.as_view()),
    path("refresh", TokenRefreshView.as_view()),
    path("me", MeView.as_view()),
    path("change-password", ChangePasswordView.as_view()),
    path("delete-account", DeleteAccountView.as_view()),
]