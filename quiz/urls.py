from django.urls import path

from .views import (
    AttemptDetailView,
    AttemptListView,
    PerformanceView,
    QuizDetailView,
    QuizGenerateView,
    QuizListView,
    QuizSubmitView,
)

urlpatterns = [
    path("", QuizListView.as_view()),
    path("generate", QuizGenerateView.as_view()),
    path("attempts", AttemptListView.as_view()),
    path("attempts/<int:pk>", AttemptDetailView.as_view()),
    path("performance", PerformanceView.as_view()),
    path("<int:pk>", QuizDetailView.as_view()),
    path("<int:pk>/submit", QuizSubmitView.as_view()),
]
