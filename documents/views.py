"""
FILE: documents/views.py
PURPOSE: The PDF API endpoints. All of them need a logged-in user (Bearer token).

  POST   /api/documents/upload        -> upload a PDF (multipart form: file, title)
                                         answers at once with status "processing";
                                         the work continues in the background
  GET    /api/documents/              -> list my PDFs
  GET    /api/documents/<id>          -> details + status (poll this until "ready")
  DELETE /api/documents/<id>          -> delete a PDF and its chunks
  POST   /api/documents/<id>/ask      -> ask a question about a PDF
  GET    /api/documents/<id>/summary  -> the saved summary ("" if none yet)
  POST   /api/documents/<id>/summary  -> make the summary (or return the saved one);
                                         send {"regenerate": true} to write a new one
"""
import logging

from django.conf import settings
from django.shortcuts import get_object_or_404
from kombu.exceptions import OperationalError
from rest_framework import generics, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.groq import AIError

from .models import Document
from .serializers import AskSerializer, DocumentSerializer
from .services import answer_question, summarize_document
from .tasks import process_document_task

logger = logging.getLogger(__name__)


class DocumentUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]  # needed for file uploads

    def post(self, request):
        # 1) Validate the file
        upload = request.FILES.get("file")
        if upload is None:
            return Response({"error": "Send the PDF in a form field named 'file'."}, status=400)
        if not upload.name.lower().endswith(".pdf"):
            return Response({"error": "Only .pdf files are allowed."}, status=400)
        if upload.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
            return Response({"error": f"File is larger than {settings.MAX_UPLOAD_MB} MB."}, status=400)
        if upload.read(5) != b"%PDF-":  # every real PDF starts with these bytes
            return Response({"error": "This does not look like a real PDF file."}, status=400)
        upload.seek(0)  # go back to the start after peeking

        # 2) Save the file + database row (status starts as "processing")
        title = (request.data.get("title") or upload.name)[:200]
        document = Document.objects.create(user=request.user, title=title, file=upload)

        # 3) Hand the slow work to the background worker and answer immediately
        try:
            process_document_task.delay(document.id)
        except OperationalError as e:  # Redis is not reachable
            logger.error("Could not reach Redis (Celery broker): %s", e)
            document.delete()
            return Response(
                {"error": "The background service is not available. Please try again shortly."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # 202 Accepted = "received, still working on it"
        return Response(DocumentSerializer(document).data, status=status.HTTP_202_ACCEPTED)


class DocumentListView(generics.ListAPIView):
    serializer_class = DocumentSerializer

    def get_queryset(self):
        # Only the logged-in user's own PDFs (privacy)
        return Document.objects.filter(user=self.request.user)


class DocumentDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = DocumentSerializer

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)


class DocumentAskView(APIView):
    def post(self, request, pk):
        document = get_object_or_404(Document, pk=pk, user=request.user)
        if document.status == "processing":
            return Response({"error": "This PDF is still being processed. Please wait a moment."}, status=400)
        if document.status == "failed":
            return Response({"error": document.error_message or "Processing this PDF failed."}, status=400)

        s = AskSerializer(data=request.data)
        s.is_valid(raise_exception=True)

        try:
            answer, chunks = answer_question(document, s.validated_data["question"])
        except AIError as e:
            return Response({"error": str(e)}, status=status.HTTP_502_BAD_GATEWAY)

        return Response(
            {
                "answer": answer,
                # Show where the answer came from, so the student can verify it
                "sources": [{"page": c.page, "text": c.content[:200]} for c in chunks],
            }
        )


class DocumentSummaryView(APIView):
    def get(self, request, pk):
        document = get_object_or_404(Document, pk=pk, user=request.user)
        return Response({"summary": document.summary})

    def post(self, request, pk):
        document = get_object_or_404(Document, pk=pk, user=request.user)
        if document.status == "processing":
            return Response({"error": "This PDF is still being processed. Please wait a moment."}, status=400)
        if document.status == "failed":
            return Response({"error": document.error_message or "Processing this PDF failed."}, status=400)

        regenerate = str(request.data.get("regenerate", "")).lower() in ("true", "1")
        if document.summary and not regenerate:
            return Response({"summary": document.summary, "cached": True})

        try:
            summary = summarize_document(document)
        except AIError as e:
            return Response({"error": str(e)}, status=status.HTTP_502_BAD_GATEWAY)

        document.summary = summary
        document.save(update_fields=["summary"])
        return Response({"summary": summary, "cached": False})