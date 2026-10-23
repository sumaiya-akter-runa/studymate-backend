"""
FILE: documents/serializers.py
PURPOSE: Converts database objects <-> JSON and validates what Flutter sends.
"""
from rest_framework import serializers

from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ("id", "title", "status", "error_message", "page_count", "chunk_count", "created_at")


class AskSerializer(serializers.Serializer):
    """What Flutter sends to ask a question about a PDF."""
    question = serializers.CharField(max_length=1000)
