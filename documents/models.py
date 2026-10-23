"""
FILE: documents/models.py
PURPOSE: Database tables for uploaded PDFs and their searchable chunks.

  Document = one uploaded PDF (owned by one user)
  Chunk    = one small piece of text from that PDF + its embedding vector

Relationship:  User 1 ---- * Document 1 ---- * Chunk
"""
from django.conf import settings
from django.db import models
from pgvector.django import VectorField


class Document(models.Model):
    STATUS_CHOICES = [
        ("processing", "Processing"),
        ("ready", "Ready"),
        ("failed", "Failed"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="documents"
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="documents/")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="processing")
    error_message = models.TextField(blank=True)  # why processing failed (shown to the user)
    page_count = models.PositiveIntegerField(default=0)
    chunk_count = models.PositiveIntegerField(default=0)
    summary = models.TextField(blank=True)  # AI summary + key points (Markdown), saved after the first request
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest first

    def delete(self, *args, **kwargs):
        # Also remove the PDF file from disk, not only the database row
        self.file.delete(save=False)
        super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.user.email})"


class Chunk(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    page = models.PositiveIntegerField()          # which PDF page this text came from
    chunk_index = models.PositiveIntegerField()   # order inside the document
    content = models.TextField()
    # The embedding: a list of numbers describing the meaning of `content`.
    # dimensions must match settings.EMBEDDING_DIMENSIONS.
    embedding = VectorField(dimensions=768)

    class Meta:
        ordering = ["document", "chunk_index"]