"""
FILE: chat/models.py
PURPOSE: Defines how chat data is stored in the database.

Two tables:
  Conversation = one whole chat thread (e.g. "Talking about photosynthesis")
  Message      = a single message inside a conversation (from the user or the AI)

Relationship:  User 1 ---- * Conversation 1 ---- * Message
"""
from django.conf import settings
from django.db import models


class Conversation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversations"
    )
    title = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest conversations first

    def __str__(self):
        return f"{self.user.email}: {self.title}"


class Message(models.Model):
    ROLE_CHOICES = [("user", "User"), ("assistant", "Assistant")]

    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="messages"
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]  # oldest message first, like a real chat
