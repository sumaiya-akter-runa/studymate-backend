"""
FILE: users/views.py
PURPOSE: Account endpoints.

  RegisterView       POST   /api/auth/register
  MeView             GET    /api/auth/me              -> id, email, first_name
                     PATCH  /api/auth/me              {first_name}
  ChangePasswordView POST   /api/auth/change-password {old_password, new_password}
  DeleteAccountView  POST   /api/auth/delete-account  {password}
"""
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegisterSerializer, UserSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        first_name = str(request.data.get("first_name") or "").strip()
        if not first_name or len(first_name) > 50:
            return Response({"error": "Enter a name (max 50 characters)."}, status=400)
        request.user.first_name = first_name
        request.user.save(update_fields=["first_name"])
        return Response(UserSerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        old = request.data.get("old_password", "")
        new = request.data.get("new_password", "")
        if not user.check_password(old):
            return Response({"error": "Current password is incorrect."}, status=400)
        if old == new:
            return Response({"error": "The new password must be different."}, status=400)
        try:
            validate_password(new, user)  # same rules as registration
        except ValidationError as e:
            return Response({"error": " ".join(e.messages)}, status=400)
        user.set_password(new)
        user.save()
        return Response({"ok": True})


class DeleteAccountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        if not user.check_password(request.data.get("password", "")):
            return Response({"error": "Password is incorrect."}, status=400)
        user.delete()  # chats, PDFs records, quizzes and attempts are removed with the user
        return Response({"ok": True})