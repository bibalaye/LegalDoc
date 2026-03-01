"""
PayDunya payment service for LegalDoc AI.

PayDunya handles Mobile Money payments in Africa:
  - Wave
  - Orange Money
  - MTN Mobile Money
  - Free Money

Flow (redirect-based):
  1. Backend creates an invoice via PayDunya API
  2. Frontend redirects user to PayDunya payment page
  3. User pays via Mobile Money
  4. PayDunya sends callback (IPN) to our server
  5. We verify the payment and trigger document generation

All calls to the PayDunya API are isolated in this module (service layer).
"""

import hashlib
import hmac
import json
import logging
from decimal import Decimal

import requests
from django.conf import settings
from django.db import transaction

logger = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# PayDunya API configuration
# --------------------------------------------------------------------------- #

PAYDUNYA_BASE_URL = "https://app.paydunya.com/api/v1"
PAYDUNYA_SANDBOX_URL = "https://app.paydunya.com/sandbox-api/v1"


def _get_base_url() -> str:
    """Return the appropriate PayDunya API base URL."""
    if settings.DEBUG:
        return PAYDUNYA_SANDBOX_URL
    return PAYDUNYA_BASE_URL


def _get_headers() -> dict:
    """Build the PayDunya API request headers."""
    return {
        "Content-Type": "application/json",
        "PAYDUNYA-MASTER-KEY": settings.PAYDUNYA_MASTER_KEY,
        "PAYDUNYA-PRIVATE-KEY": settings.PAYDUNYA_PRIVATE_KEY,
        "PAYDUNYA-TOKEN": settings.PAYDUNYA_TOKEN,
    }


# --------------------------------------------------------------------------- #
# Invoice creation
# --------------------------------------------------------------------------- #

def create_invoice(document_request) -> dict:
    """
    Create a PayDunya invoice for a document request.

    Args:
        document_request: The DocumentRequest instance (must have document_type).

    Returns:
        dict with:
          - invoice_url: The URL to redirect the user to for payment
          - token: The PayDunya invoice token
          - amount: The amount in FCFA

    Raises:
        Exception: If PayDunya API call fails.
    """
    from payments.models import Payment

    price_eur = Decimal(str(document_request.document_type.price))
    # Convert EUR to FCFA (approximate rate — PayDunya works in FCFA)
    # In production, use a real exchange rate service
    eur_to_xof_rate = Decimal("655.957")  # Fixed CFA franc peg
    amount_xof = int(price_eur * eur_to_xof_rate)

    callback_url = f"{settings.BASE_URL}/api/payments/paydunya/callback/"
    return_url = f"{settings.FRONTEND_URL}/payment/success"
    cancel_url = f"{settings.FRONTEND_URL}/payment/cancel"

    payload = {
        "invoice": {
            "total_amount": amount_xof,
            "description": (
                f"LegalDoc AI — {document_request.document_type.name} "
                f"(réf. #{document_request.pk})"
            ),
        },
        "store": {
            "name": "LegalDoc AI",
            "tagline": "Documents juridiques professionnels",
            "website_url": settings.BASE_URL,
        },
        "custom_data": {
            "document_request_id": str(document_request.pk),
            "document_type": document_request.document_type.slug,
            "email": document_request.email,
        },
        "actions": {
            "callback_url": callback_url,
            "return_url": return_url,
            "cancel_url": cancel_url,
        },
    }

    logger.info(
        "Creating PayDunya invoice — request=#%d, amount=%d XOF",
        document_request.pk,
        amount_xof,
    )

    try:
        response = requests.post(
            f"{_get_base_url()}/checkout-invoice/create",
            headers=_get_headers(),
            json=payload,
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        logger.exception(
            "PayDunya invoice creation failed for request #%d: %s",
            document_request.pk,
            e,
        )
        raise

    data = response.json()

    if data.get("response_code") != "00":
        error_msg = data.get("response_text", "Unknown error")
        logger.error(
            "PayDunya invoice creation error: %s — request=#%d",
            error_msg,
            document_request.pk,
        )
        raise ValueError(f"PayDunya error: {error_msg}")

    invoice_token = data.get("token", "")
    invoice_url = data.get("response_text", "")

    # Save the PayDunya token as payment_intent_id
    document_request.payment_intent_id = f"paydunya_{invoice_token}"
    document_request.save(update_fields=["payment_intent_id", "updated_at"])

    # Create a pending Payment record
    Payment.objects.create(
        document_request=document_request,
        provider=Payment.PROVIDER_PAYDUNYA,
        provider_transaction_id=f"paydunya_{invoice_token}",
        amount=price_eur,
        currency="XOF",
        status=Payment.STATUS_PENDING,
        raw_response=data,
    )

    logger.info(
        "PayDunya invoice created — token=%s, url=%s",
        invoice_token,
        invoice_url,
    )

    return {
        "invoice_url": invoice_url,
        "token": invoice_token,
        "amount": amount_xof,
        "currency": "XOF",
    }


# --------------------------------------------------------------------------- #
# Callback (IPN) processing
# --------------------------------------------------------------------------- #

def verify_invoice(invoice_token: str) -> dict:
    """
    Verify a PayDunya invoice status via the API.

    Args:
        invoice_token: The PayDunya invoice token.

    Returns:
        The invoice data from PayDunya API.
    """
    logger.info("Verifying PayDunya invoice — token=%s", invoice_token)

    try:
        response = requests.get(
            f"{_get_base_url()}/checkout-invoice/confirm/{invoice_token}",
            headers=_get_headers(),
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        logger.exception(
            "PayDunya invoice verification failed — token=%s: %s",
            invoice_token,
            e,
        )
        raise

    data = response.json()
    logger.info("PayDunya invoice status: %s", data.get("status"))
    return data


def handle_callback(callback_data: dict) -> dict:
    """
    Handle a PayDunya IPN callback.

    Flow:
      1. Extract the invoice token from callback data
      2. Verify invoice status via PayDunya API
      3. If completed → update Payment + DocumentRequest + trigger generation
      4. If failed → update Payment status

    Args:
        callback_data: The POST body from PayDunya callback.

    Returns:
        dict with status information.
    """
    from documents.models import DocumentRequest
    from documents.tasks import generate_document_task
    from payments.models import Payment

    # PayDunya sends the data in different formats depending on the event
    invoice_token = callback_data.get("data", {}).get("invoice", {}).get("token", "")
    if not invoice_token:
        # Try alternative format
        invoice_token = callback_data.get("invoice", {}).get("token", "")

    if not invoice_token:
        logger.error("PayDunya callback: no invoice token found in data.")
        return {"status": "error", "reason": "missing_token"}

    paydunya_id = f"paydunya_{invoice_token}"

    # Verify with PayDunya API
    try:
        invoice_data = verify_invoice(invoice_token)
    except Exception:
        logger.exception("Failed to verify PayDunya invoice %s", invoice_token)
        return {"status": "error", "reason": "verification_failed"}

    invoice_status = invoice_data.get("status", "")

    # Find the Payment record
    try:
        payment = Payment.objects.select_related(
            "document_request"
        ).get(
            provider_transaction_id=paydunya_id,
            provider=Payment.PROVIDER_PAYDUNYA,
        )
    except Payment.DoesNotExist:
        logger.error(
            "No Payment found for PayDunya token %s — ignoring.", invoice_token
        )
        return {"status": "ignored", "reason": "payment_not_found"}

    # Idempotence check
    if payment.status == Payment.STATUS_SUCCEEDED:
        logger.warning(
            "PayDunya payment %s already succeeded — skipping.",
            paydunya_id,
        )
        return {"status": "ignored", "reason": "already_processed"}

    if invoice_status == "completed":
        # Payment succeeded
        with transaction.atomic():
            payment.status = Payment.STATUS_SUCCEEDED
            payment.raw_response = invoice_data
            payment.save(update_fields=["status", "raw_response", "updated_at"])

            doc_request = payment.document_request
            doc_request.status = DocumentRequest.STATUS_PAID
            doc_request.save(update_fields=["status", "updated_at"])

        logger.info(
            "PayDunya payment succeeded — request=#%d, token=%s → triggering generation",
            doc_request.pk,
            invoice_token,
        )

        # Trigger async document generation
        generate_document_task.delay(doc_request.pk)

        return {
            "status": "processed",
            "request_id": doc_request.pk,
            "payment_id": payment.pk,
        }

    elif invoice_status in ("failed", "cancelled"):
        payment.status = Payment.STATUS_FAILED
        payment.raw_response = invoice_data
        payment.save(update_fields=["status", "raw_response", "updated_at"])

        logger.warning(
            "PayDunya payment %s — token=%s",
            invoice_status,
            invoice_token,
        )
        return {"status": "processed", "payment_status": invoice_status}

    else:
        logger.info(
            "PayDunya invoice status '%s' — no action taken for token %s",
            invoice_status,
            invoice_token,
        )
        return {"status": "pending", "invoice_status": invoice_status}


# --------------------------------------------------------------------------- #
# Refund (PayDunya doesn't support automated refunds via API in all cases)
# --------------------------------------------------------------------------- #

def refund_payment(payment_intent_id: str) -> dict:
    """
    Handle refund for a PayDunya payment.

    PayDunya's refund process is manual in most cases.
    This function logs the refund request and updates the Payment status.
    A notification should be sent to the admin for manual processing.

    Args:
        payment_intent_id: The PayDunya payment identifier (paydunya_<token>).

    Returns:
        dict with refund status.
    """
    from payments.models import Payment

    if not payment_intent_id:
        logger.warning("No payment_intent_id — cannot refund.")
        return {"status": "skipped", "reason": "no_payment_intent"}

    logger.warning(
        "PayDunya refund requested — id=%s (manual processing required)",
        payment_intent_id,
    )

    try:
        payment = Payment.objects.get(
            provider_transaction_id=payment_intent_id,
            provider=Payment.PROVIDER_PAYDUNYA,
        )
        payment.status = Payment.STATUS_REFUNDED
        payment.save(update_fields=["status", "updated_at"])
        logger.info("Payment %s marked as refunded (manual).", payment_intent_id)
    except Payment.DoesNotExist:
        logger.warning(
            "Payment record not found for refund — id=%s", payment_intent_id
        )

    # TODO: Send admin notification for manual refund processing
    return {
        "status": "refund_requested",
        "note": "PayDunya refunds require manual processing.",
        "payment_intent_id": payment_intent_id,
    }
