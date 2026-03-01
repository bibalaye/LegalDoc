"""
Celery tasks for document generation — LegalDoc AI.

Main task: generate_document_task
Flow:
  1. Load DocumentRequest
  2. Set status → 'generating'
  3. Build prompt from type + answers
  4. Call AI provider (GPT-4o or Gemini Flash)
  5. Render HTML → PDF via WeasyPrint
  6. Create GeneratedDocument with download token (72h expiry)
  7. Set status → 'completed'
  8. Send download email (placeholder)
"""

import logging
from datetime import timedelta

from celery import shared_task
from django.core.files.base import ContentFile
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    max_retries=2,
    default_retry_delay=30,
    acks_late=True,
)
def generate_document_task(self, request_id: int) -> dict:
    """
    Asynchronous document generation task.

    Args:
        request_id: The ID of the DocumentRequest to process.

    Returns:
        A dict with the download_token on success.
    """
    from documents.models import DocumentRequest, GeneratedDocument
    from documents.pdf_generator import generate_pdf
    from documents.prompts import build_prompt
    from documents.services.ai_service import generate_legal_document

    logger.info("=== Starting document generation for request #%d ===", request_id)

    # ─── 1. Load the request ────────────────────────────────────────────
    try:
        doc_request = DocumentRequest.objects.select_related(
            "document_type"
        ).get(pk=request_id)
    except DocumentRequest.DoesNotExist:
        logger.error("DocumentRequest #%d not found — aborting.", request_id)
        return {"error": f"DocumentRequest #{request_id} not found"}

    # ─── 2. Set status to 'generating' ──────────────────────────────────
    doc_request.status = DocumentRequest.STATUS_GENERATING
    doc_request.save(update_fields=["status", "updated_at"])
    logger.info("Request #%d status → generating", request_id)

    try:
        # ─── 3. Build the prompt ────────────────────────────────────────
        prompt = build_prompt(
            doc_request.document_type.slug,
            doc_request.answers,
        )
        logger.info(
            "Prompt built — type=%s, length=%d chars",
            doc_request.document_type.slug,
            len(prompt),
        )

        # ─── 4. Call AI provider ────────────────────────────────────────
        ai_content = generate_legal_document(prompt)
        logger.info(
            "AI content generated — %d chars for request #%d",
            len(ai_content),
            request_id,
        )

        # ─── 5. Generate PDF ───────────────────────────────────────────
        reference = str(doc_request.pk).upper().zfill(8)
        pdf_bytes = generate_pdf(
            ai_content=ai_content,
            doc_type_name=doc_request.document_type.name,
            reference=reference,
            doc_type_slug=doc_request.document_type.slug,
        )
        logger.info(
            "PDF generated — %d bytes for request #%d",
            len(pdf_bytes),
            request_id,
        )

        # ─── 6. Save GeneratedDocument ──────────────────────────────────
        generated_doc, _ = GeneratedDocument.objects.update_or_create(
            request=doc_request,
            defaults={
                "ai_content": ai_content,
                "expires_at": timezone.now() + timedelta(hours=72),
            },
        )

        filename = f"legaldoc_{doc_request.pk}_{doc_request.document_type.slug}.pdf"
        generated_doc.pdf_file.save(filename, ContentFile(pdf_bytes))
        logger.info(
            "GeneratedDocument #%d created — token=%s, file=%s",
            generated_doc.pk,
            generated_doc.download_token,
            filename,
        )

        # ─── 7. Set status to 'completed' ──────────────────────────────
        doc_request.status = DocumentRequest.STATUS_COMPLETED
        doc_request.save(update_fields=["status", "updated_at"])
        logger.info("Request #%d status → completed ✅", request_id)

        # ─── 8. Send download email (placeholder) ──────────────────────
        _send_download_email(
            email=doc_request.email,
            download_token=str(generated_doc.download_token),
            doc_type_name=doc_request.document_type.name,
        )

        return {
            "status": "completed",
            "download_token": str(generated_doc.download_token),
            "request_id": request_id,
        }

    except Exception as exc:
        logger.exception(
            "Document generation FAILED for request #%d: %s",
            request_id,
            exc,
        )

        # Set status to 'failed'
        doc_request.status = DocumentRequest.STATUS_FAILED
        doc_request.save(update_fields=["status", "updated_at"])

        # Trigger refund (placeholder — implemented in S4/S5)
        _trigger_refund(doc_request)

        # Retry if attempts remain
        if self.request.retries < self.max_retries:
            logger.info(
                "Retrying generation for request #%d (attempt %d/%d)",
                request_id,
                self.request.retries + 1,
                self.max_retries,
            )
            raise self.retry(exc=exc)

        return {
            "status": "failed",
            "error": str(exc),
            "request_id": request_id,
        }


# --------------------------------------------------------------------------- #
# Placeholder helpers (to be implemented in S4/S5)
# --------------------------------------------------------------------------- #

def _send_download_email(email: str, download_token: str, doc_type_name: str):
    """
    Send the download link email to the user.

    TODO (Session S4): Implement with Django send_mail + SendGrid.
    """
    logger.info(
        "📧 [PLACEHOLDER] Sending download email — "
        "to=%s, token=%s, doc=%s",
        email,
        download_token,
        doc_type_name,
    )


def _trigger_refund(doc_request):
    """
    Trigger an automatic refund when generation fails (ADR-008).

    Routes to the correct provider based on payment_intent_id prefix:
      - "paydunya_..." → PayDunya refund (manual)
      - "pi_..."       → Stripe refund (automatic)
    """
    if not doc_request.payment_intent_id:
        logger.warning(
            "No payment_intent_id for request #%d — skipping refund.",
            doc_request.pk,
        )
        return

    try:
        payment_id = doc_request.payment_intent_id

        if payment_id.startswith("paydunya_"):
            from payments.services.paydunya_service import refund_payment
        else:
            from payments.services.stripe_service import refund_payment

        result = refund_payment(payment_id)
        logger.info(
            "Refund result for request #%d: %s",
            doc_request.pk,
            result,
        )
    except Exception as exc:
        logger.exception(
            "Refund FAILED for request #%d (intent=%s): %s",
            doc_request.pk,
            doc_request.payment_intent_id,
            exc,
        )

