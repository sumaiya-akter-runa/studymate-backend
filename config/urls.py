"""
FILE: config/urls.py
PURPOSE: The project's address book. /api/auth/... goes to the users app,
         /api/chat/... goes to the chat app.
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("users.urls")),
    path("api/chat/", include("chat.urls")),
    path("api/documents/", include("documents.urls")),
    path("api/quiz/", include("quiz.urls")),
]
