"""
FILE: quiz/models.py
PURPOSE: Database tables for quizzes, questions, and the student's attempts.

  Quiz          = one generated set of questions about one PDF
  Question      = one multiple-choice question (4 options, 1 correct)
  Attempt       = one time a student took a quiz (a quiz can be retaken)
  AttemptAnswer = the option the student chose for one question in one attempt

Relationship:
  User 1--* Quiz 1--* Question
  Quiz 1--* Attempt 1--* AttemptAnswer *--1 Question

If a PDF is deleted we keep its quizzes and results (document becomes empty),
so the student's performance history is not lost.
"""
from django.conf import settings
from django.db import models

from documents.models import Document


class Quiz(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quizzes")
    document = models.ForeignKey(Document, on_delete=models.SET_NULL, null=True, blank=True, related_name="quizzes")
    title = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField()
    options = models.JSONField()                       # list of 4 strings
    correct_index = models.PositiveSmallIntegerField() # 0..3, position of the right option
    explanation = models.TextField(blank=True)
    topic = models.CharField(max_length=60, blank=True) # used for performance analysis

    class Meta:
        ordering = ["id"]


class Attempt(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    score = models.PositiveSmallIntegerField(default=0)
    total = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="answers")
    selected_index = models.PositiveSmallIntegerField(null=True, blank=True)  # null = skipped
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["question_id"]
