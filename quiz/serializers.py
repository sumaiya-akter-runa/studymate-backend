"""
FILE: quiz/serializers.py
PURPOSE: Validates what Flutter sends and shapes what we return.

Important: the question serializer does NOT include correct_index or explanation.
The student only sees the answers AFTER submitting (see attempt_result).
"""
from rest_framework import serializers

from .config import DEFAULT_QUESTIONS, MAX_QUESTIONS, OPTIONS_PER_QUESTION
from .models import Attempt, Question, Quiz
from .stats import percentage


class GenerateSerializer(serializers.Serializer):
    document_id = serializers.IntegerField()
    num_questions = serializers.IntegerField(min_value=1, max_value=MAX_QUESTIONS, default=DEFAULT_QUESTIONS)
    difficulty = serializers.ChoiceField(choices=["easy", "medium", "hard"], default="medium")
    # Optional: practice the student's weak topics, e.g. ["Photosynthesis", "Cell wall"]
    focus_topics = serializers.ListField(
        child=serializers.CharField(max_length=100, allow_blank=False),
        required=False,
        allow_empty=True,
        max_length=5,
    )


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ("id", "text", "options")  # no correct answer here on purpose


class QuizSerializer(serializers.ModelSerializer):
    document_id = serializers.IntegerField(read_only=True)
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ("id", "title", "document_id", "created_at", "questions")


class QuizListSerializer(serializers.ModelSerializer):
    document_id = serializers.IntegerField(read_only=True)
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Quiz
        fields = ("id", "title", "document_id", "question_count", "created_at")


class AnswerItemSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    # null (or missing) means the student skipped the question
    selected_index = serializers.IntegerField(
        required=False, allow_null=True, min_value=0, max_value=OPTIONS_PER_QUESTION - 1
    )


class SubmitSerializer(serializers.Serializer):
    answers = AnswerItemSerializer(many=True, allow_empty=False, max_length=50)


class AttemptSerializer(serializers.ModelSerializer):
    quiz_id = serializers.IntegerField(read_only=True)
    quiz_title = serializers.CharField(source="quiz.title", read_only=True)
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = Attempt
        fields = ("id", "quiz_id", "quiz_title", "score", "total", "percentage", "created_at")

    def get_percentage(self, obj):
        return percentage(obj.score, obj.total)