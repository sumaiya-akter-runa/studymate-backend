from django.urls import path

from .views import (
    ChatView,
    ConversationDetailView,
    ConversationListView,
    ConversationDeleteView,
)

urlpatterns = [
    path("", ChatView.as_view()),
    path("conversations", ConversationListView.as_view()),
    path("conversations/<int:pk>", ConversationDetailView.as_view()),
    path(
        "conversations/<int:pk>/delete",
        ConversationDeleteView.as_view(),
    ),
]