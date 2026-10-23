"""
FILE: chat/serializers.py
PURPOSE: Converts database objects <-> JSON (the format Flutter understands),
         and validates the data Flutter sends us.
"""
from rest_framework import serializers

from .models import Conversation, Message


class ChatRequestSerializer(serializers.Serializer):
    """What Flutter sends: the new message, and optionally which conversation it belongs to."""
    message = serializers.CharField(max_length=4000)
    conversation_id = serializers.IntegerField(required=False)


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ("id", "role", "content", "created_at")


class ConversationSerializer(serializers.ModelSerializer):
    """Short version, used for the conversation list."""
    class Meta:
        model = Conversation
        fields = ("id", "title", "created_at")


class ConversationDetailSerializer(serializers.ModelSerializer):
    """Full version, includes every message in the conversation."""
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ("id", "title", "created_at", "messages")
