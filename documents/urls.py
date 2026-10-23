from django.urls import path

from .views import (
    DocumentAskView,
    DocumentDetailView,
    DocumentListView,
    DocumentSummaryView,
    DocumentUploadView,
)

urlpatterns = [
    path("", DocumentListView.as_view()),
    path("upload", DocumentUploadView.as_view()),
    path("<int:pk>", DocumentDetailView.as_view()),
    path("<int:pk>/ask", DocumentAskView.as_view()),
    path("<int:pk>/summary", DocumentSummaryView.as_view()),
]