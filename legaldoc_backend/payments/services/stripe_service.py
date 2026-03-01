"""
Stripe payment service for LegalDoc AI.

Handles:
  - Creating PaymentIntents
  - Processing webhook events
  - Refunding payments

All calls to the Stripe API are isolated in this module (service layer).
"""

import logging
from decimal import Decimal

import stripe
from django.conf import settings
from django.db import transaction

logger = logging.getLogger(__name__)

# Configure Stripe API key at module level
stripe.api_key = settings.STRIPE_SECRET_KEY


# --------------------------------------------------------------------------- #
# PaymentIntent creation
# --------------------------------------------------------------------------- #

def create_payment_intent(document_request) -> dict:
    """
    Create a Stripe PaymentIntent for a document request.

    Args:
        document_request: The DocumentRequest instance (must have document_type).

    Returns:
        dict with:
          - client_secret: The secret to confirm payment on the frontend
          - payment_intent_id: The Stripe PaymentIntent ID
          - amount: The amount in cents
          - currency: The currency code
    """
    from payments.models import Payment

    price = document_request.document_type.price
    # Stripe expects amount in cents (490 = 4.90€)
    amount_cents = int(Decimal(str(price)) * 100)
    currency = "eur"

    logger.info(
        "Creating PaymentIntent — request=#%d, amount=%d cents, currency=%s",
        document_request.pk,
        amount_cents,
        currency,
    )

    try:
        intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency=currency,
            metadata={
                "document_request_id": str(document_request.pk),
                "document_type": document_request.document_type.slug,
                "email": document_request.email,
            },
            description=(
                f"LegalDoc AI — {document_request.document_type.name} "
                f"(req #{document_request.pk})"
            ),
            receipt_email=document_request.email,
        )
    except stripe.StripeError as e:
        logger.exception(
            "Stripe PaymentIntent creation failed for request #%d: %s",
            document_request.pk,
            e,
        )
        raise

    # Save the payment_intent_id on the DocumentRequest
    document_request.payment_intent_id = intent.id
    document_request.save(update_fields=["payment_intent_id", "updated_at"])

    # Create a pending Payment record
    Payment.objects.create(
        document_request=document_request,
        provider=Payment.PROVIDER_STRIPE,
        provider_transaction_id=intent.id,
        amount=price,
        currency=currency.upper(),
        status=Payment.STATUS_PENDING,
    )

    logger.info(
        "PaymentIntent created — id=%s, client_secret=%s...%s",
        intent.id,
        intent.client_secret[:12],
        intent.client_secret[-4:],
    )

    return {
        "client_secret": intent.client_secret,
        "payment_intent_id": intent.id,
        "amount": amount_cents,
        "currency": currency,
    }


# --------------------------------------------------------------------------- #
# Webhook event processing
# --------------------------------------------------------------------------- #

def construct_webhook_event(payload: bytes, sig_header: str) -> stripe.Event:
    """
    Verify and construct a Stripe webhook event.

    Args:
        payload: Raw request body bytes.
        sig_header: The Stripe-Signature header value.

    Returns:
        The verified stripe.Event object.

    Raises:
        stripe.SignatureVerificationError: If the signature is invalid.
        ValueError: If the payload is invalid.
    """
    return stripe.Webhook.construct_event(
        payload,
        sig_header,
        settings.STRIPE_WEBHOOK_SECRET,
    )


def handle_payment_succeeded(payment_intent: dict) -> dict:
    """
    Handle a successful payment (payment_intent.succeeded event).

    Flow:
      1. Find the Payment by provider_transaction_id
      2. Update Payment status → succeeded
      3. Update DocumentRequest status → paid
      4. Trigger document generation via Celery

    Args:
        payment_intent: The Stripe PaymentIntent object from the webhook.

    Returns:
        dict with status information.
    """
    from documents.models import DocumentRequest
    from documents.tasks import generate_document_task
    from payments.models import Payment

    intent_id = payment_intent["id"]
    logger.info("Processing payment_intent.succeeded — id=%s", intent_id)

    # 1. Find the Payment record
    try:
        payment = Payment.objects.select_related(
            "document_request"
        ).get(
            provider_transaction_id=intent_id,
            provider=Payment.PROVIDER_STRIPE,
        )
    except Payment.DoesNotExist:
        logger.error(
            "No Payment found for PaymentIntent %s — ignoring.", intent_id
        )
        return {"status": "ignored", "reason": "payment_not_found"}

    # Idempotence check
    if payment.status == Payment.STATUS_SUCCEEDED:
        logger.warning(
            "Payment %s already succeeded — skipping duplicate webhook.",
            intent_id,
        )
        return {"status": "ignored", "reason": "already_processed"}

    # 2. Update Payment
    with transaction.atomic():
        payment.status = Payment.STATUS_SUCCEEDED
        payment.raw_response = dict(payment_intent)
        payment.save(update_fields=["status", "raw_response", "updated_at"])

        # 3. Update DocumentRequest
        doc_request = payment.document_request
        doc_request.status = DocumentRequest.STATUS_PAID
        doc_request.save(update_fields=["status", "updated_at"])

    logger.info(
        "Payment succeeded — request=#%d, intent=%s → triggering generation",
        doc_request.pk,
        intent_id,
    )

    # 4. Trigger async document generation
    generate_document_task.delay(doc_request.pk)

    return {
        "status": "processed",
        "request_id": doc_request.pk,
        "payment_id": payment.pk,
    }


def handle_payment_failed(payment_intent: dict) -> dict:
    """
    Handle a failed payment (payment_intent.payment_failed event).

    Updates the Payment status to failed.
    """
    from payments.models import Payment

    intent_id = payment_intent["id"]
    logger.warning("Processing payment_intent.payment_failed — id=%s", intent_id)

    try:
        payment = Payment.objects.get(
            provider_transaction_id=intent_id,
            provider=Payment.PROVIDER_STRIPE,
        )
    except Payment.DoesNotExist:
        logger.error("No Payment found for failed intent %s", intent_id)
        return {"status": "ignored", "reason": "payment_not_found"}

    payment.status = Payment.STATUS_FAILED
    payment.raw_response = dict(payment_intent)
    payment.save(update_fields=["status", "raw_response", "updated_at"])

    logger.info("Payment marked as failed — intent=%s", intent_id)
    return {"status": "processed", "payment_id": payment.pk}


# --------------------------------------------------------------------------- #
# Refund
# --------------------------------------------------------------------------- #

def refund_payment(payment_intent_id: str) -> dict:
    """
    Issue a full refund for a Stripe PaymentIntent.

    Called automatically when document generation fails (ADR-008).

    Args:
        payment_intent_id: The Stripe PaymentIntent ID.

    Returns:
        dict with refund status.
    """
    from payments.models import Payment

    if not payment_intent_id:
        logger.warning("No payment_intent_id provided — cannot refund.")
        return {"status": "skipped", "reason": "no_payment_intent"}

    logger.info("Initiating refund for PaymentIntent %s", payment_intent_id)

    try:
        refund = stripe.Refund.create(
            payment_intent=payment_intent_id,
        )
    except stripe.StripeError as e:
        logger.exception(
            "Stripe refund failed for %s: %s", payment_intent_id, e
        )
        return {"status": "failed", "error": str(e)}

    # Update Payment record
    try:
        payment = Payment.objects.get(
            provider_transaction_id=payment_intent_id,
            provider=Payment.PROVIDER_STRIPE,
        )
        payment.status = Payment.STATUS_REFUNDED
        payment.save(update_fields=["status", "updated_at"])
    except Payment.DoesNotExist:
        logger.warning(
            "Payment record not found for refund — intent=%s", payment_intent_id
        )

    logger.info(
        "Refund successful — intent=%s, refund_id=%s",
        payment_intent_id,
        refund.id,
    )

    return {
        "status": "refunded",
        "refund_id": refund.id,
        "payment_intent_id": payment_intent_id,
    }
