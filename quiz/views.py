"""
FILE: quiz/views.py
PURPOSE: The quiz API endpoints. All need a logged-in user (Bearer token).

  POST   /api/quiz/generate           -> make a quiz from a PDF
  GET    /api/quiz/                   -> list my quizzes
  GET    /api/quiz/<id>               -> questions of one quiz (no answers shown)
  DELETE /api/quiz/<id>               -> delete a quiz
  POST   /api/quiz/<id>/submit        -> submit answers, get score + review
  GET    /api/quiz/attempts           -> my past attempts
  GET    /api/quiz/attempts/<id>      -> full review of one attempt
  GET    /api/quiz/performance        -> scores over time, weak and strong topics
"""
from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.groq import AIError
from documents.models import Document

from .models import Attempt, Quiz
from .serializers import (
    AttemptSerializer,
    GenerateSerializer,
    QuizListSerializer,
    QuizSerializer,
    SubmitSerializer,
)
from .services import attempt_result, generate_quiz, grade_attempt, performance_summary


class QuizGenerateView(APIView):
    def post(self, request):
        s = GenerateSerializer(data=request.data)
        s.is_valid(raise_exception=True)

        # Only the user's own PDFs (privacy)
        document = get_object_or_404(Document, pk=s.validated_data["document_id"], user=request.user)
        if document.status != "ready":
            return Response({"error": "This PDF is not ready yet."}, status=400)

        try:
            quiz = generate_quiz(
                request.user, document,
                s.validated_data["num_questions"], s.validated_data["difficulty"],
            )
        except AIError as e:
            return Response({"error": str(e)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response(QuizSerializer(quiz).data, status=status.HTTP_201_CREATED)


class QuizListView(generics.ListAPIView):
    serializer_class = QuizListSerializer

    def get_queryset(self):
        return Quiz.objects.filter(user=self.request.user).annotate(question_count=Count("questions"))


class QuizDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = QuizSerializer

    def get_queryset(self):
        return Quiz.objects.filter(user=self.request.user)


class QuizSubmitView(APIView):
    def post(self, request, pk):
        quiz = get_object_or_404(Quiz, pk=pk, user=request.user)
        s = SubmitSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            attempt = grade_attempt(request.user, quiz, s.validated_data["answers"])
        except ValueError as e:
            return Response({"error": str(e)}, status=400)
        return Response(attempt_result(attempt), status=status.HTTP_201_CREATED)


class AttemptListView(generics.ListAPIView):
    serializer_class = AttemptSerializer

    def get_queryset(self):
        return Attempt.objects.filter(user=self.request.user).select_related("quiz")


class AttemptDetailView(APIView):
    def get(self, request, pk):
        attempt = get_object_or_404(Attempt, pk=pk, user=request.user)
        return Response(attempt_result(attempt))


class PerformanceView(APIView):
    def get(self, request):
        document_id = request.query_params.get("document_id")
        if document_id is not None and not document_id.isdigit():
            return Response({"error": "document_id must be a number."}, status=400)
        return Response(performance_summary(request.user, int(document_id) if document_id else None))
