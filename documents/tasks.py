"""
FILE: documents/tasks.py
PURPOSE: The background job that processes an uploaded PDF.

Flow:
  1. The upload view saves the file with status "processing" and queues this task.
  2. A Celery worker runs process_document() (read, chunk, embed, store).
  3. When done the status becomes "ready" (or "failed" with a reason).
  4. The app asks GET /api/documents/<id> now and then until the status changes.
"""
import logging

from celery import shared_task

from ai.groq import AIError

from .models import Document
from .services import process_document

logger = logging.getLogger(__name__)

MAX_RETRIES = 2            # how many times we try again when the AI service fails
RETRY_DELAY_SECONDS = 30   # wait this long before trying again


def _mark_failed(document_id, message):
    # filter().update() is used on purpose: it never re-creates a document
    # that the user deleted while we were working on it.
    Document.objects.filter(pk=document_id).update(status="failed", error_message=message[:500])


@shared_task(bind=True)
def process_document_task(self, document_id):
    try:
        document = Document.objects.get(pk=document_id)
    except Document.DoesNotExist:
        return  # the user deleted the PDF before we started

    if document.status == "ready":
        return  # already done (a queue can deliver the same job twice)

    document.chunks.all().delete()  # start clean, in case this is a retry

    try:
        process_document(document)
    except ValueError as e:
        # Unreadable PDF, no text, too large: trying again cannot help
        _mark_failed(document_id, str(e))
    except AIError as e:
        # The embedding service was busy or failed. Try again a bit later.
        if self.request.retries < MAX_RETRIES:
            raise self.retry(exc=e, countdown=RETRY_DELAY_SECONDS)
        _mark_failed(document_id, str(e))
    except Exception:
        # A bug or an unexpected problem. Never leave the PDF stuck on "processing".
        logger.exception("Unexpected error while processing document %s", document_id)
        _mark_failed(document_id, "Something went wrong while processing this PDF.")
