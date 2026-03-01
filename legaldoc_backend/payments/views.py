"""
Payment API views for LegalDoc AI.

Endpoints:
- POST /api/payments/create-intent/        → Create a Stripe PaymentIntent
- POST /api/payments/stripe/webhook/       → Handle Stripe webhook events
- POST /api/payments/create-invoice/       → Create a PayDunya invoice (Mobile Money)
- POST /api/payments/paydunya/callback/    → Handle PayDunya IPN callback
"""

import logging

from django.utils.translation import gettext_lazy as _
from django.views.decorators.csrf import csrf_exempt
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from documents.models import DocumentRequest

from .services import paydunya_service, stripe_service

logger = logging.getLogger(__name__)


# =========================================================================== #
# STRIPE
# =========================================================================== #

# --------------------------------------------------------------------------- #
# Create PaymentIntent
# --------------------------------------------------------------------------- #

@api_view(["POST"])
@permission_classes([AllowAny])
def create_payment_intent(request):
    """
    POST /api/payments/create-intent/

    Create a Stripe PaymentIntent for a document request.

    Expected body:
    {
        "document_request_id": 1,
        "session_key": "abc123"
    }
    """
    doc_request, error_response = _validate_payment_request(request)
    if error_response:
        return error_response

    try:
        result = stripe_service.create_payment_intent(doc_request)
    except Exception as e:
        logger.exception("Failed to create PaymentIntent: %s", e)
        return Response(
            {"error": {"detail": _("Payment service unavailable. Please try again.")}},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    return Response({"data": result}, status=status.HTTP_201_CREATED)


# --------------------------------------------------------------------------- #
# Stripe Webhook
# --------------------------------------------------------------------------- #

@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def stripe_webhook(request):
    """
    POST /api/payments/stripe/webhook/

    Handle Stripe webhook events.
    CSRF exempt — server-to-server call, signature verified.
    """
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")

    if not sig_header:
        logger.warning("Stripe webhook received without signature header.")
        return Response(
            {"error": "Missing Stripe-Signature header"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        event = stripe_service.construct_webhook_event(payload, sig_header)
    except ValueError:
        logger.error("Stripe webhook: invalid payload.")
        return Response({"error": "Invalid payload"}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error("Stripe webhook signature verification failed: %s", e)
        return Response({"error": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST)

    event_type = event["type"]
    logger.info("Stripe webhook received — type=%s, id=%s", event_type, event["id"])

    if event_type == "payment_intent.succeeded":
        result = stripe_service.handle_payment_succeeded(event["data"]["object"])
    elif event_type == "payment_intent.payment_failed":
        result = stripe_service.handle_payment_failed(event["data"]["object"])
    else:
        logger.info("Stripe event '%s' not handled — acknowledging.", event_type)
        result = {"status": "ignored", "reason": f"unhandled_{event_type}"}

    return Response({"data": result}, status=status.HTTP_200_OK)


# =========================================================================== #
# PAYDUNYA (Mobile Money — Wave, Orange Money, MTN)
# =========================================================================== #

# --------------------------------------------------------------------------- #
# Create Invoice
# --------------------------------------------------------------------------- #

@api_view(["POST"])
@permission_classes([AllowAny])
def create_invoice(request):
    """
    POST /api/payments/create-invoice/

    Create a PayDunya invoice for a document request (Mobile Money).

    Expected body:
    {
        "document_request_id": 1,
        "session_key": "abc123"
    }

    Returns:
    {
        "data": {
            "invoice_url": "https://app.paydunya.com/checkout/...",
            "token": "abc123",
            "amount": 3214,
            "currency": "XOF"
        }
    }
    """
    doc_request, error_response = _validate_payment_request(request)
    if error_response:
        return error_response

    try:
        result = paydunya_service.create_invoice(doc_request)
    except Exception as e:
        logger.exception("Failed to create PayDunya invoice: %s", e)
        return Response(
            {"error": {"detail": _("Mobile Money payment service unavailable. Please try again.")}},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    return Response({"data": result}, status=status.HTTP_201_CREATED)


# --------------------------------------------------------------------------- #
# PayDunya IPN Callback
# --------------------------------------------------------------------------- #

@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def paydunya_callback(request):
    """
    POST /api/payments/paydunya/callback/

    Handle PayDunya IPN (Instant Payment Notification) callbacks.
    CSRF exempt — server-to-server call from PayDunya.
    """
    callback_data = request.data

    logger.info(
        "PayDunya callback received — data keys: %s",
        list(callback_data.keys()) if isinstance(callback_data, dict) else "invalid",
    )

    if not isinstance(callback_data, dict):
        return Response(
            {"error": "Invalid callback data"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    result = paydunya_service.handle_callback(callback_data)

    return Response({"data": result}, status=status.HTTP_200_OK)


# =========================================================================== #
# Shared helpers
# =========================================================================== #

def _validate_payment_request(request):
    """
    Validate a payment creation request (shared by Stripe and PayDunya).

    Returns:
        Tuple of (doc_request, error_response).
        If error_response is not None, return it to the client.
    """
    document_request_id = request.data.get("document_request_id")
    session_key = request.data.get("session_key")

    if not document_request_id:
        return None, Response(
            {"error": {"document_request_id": _("This field is required.")}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not session_key:
        return None, Response(
            {"error": {"session_key": _("This field is required.")}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        doc_request = DocumentRequest.objects.select_related(
            "document_type"
        ).get(pk=document_request_id, session_key=session_key)
    except DocumentRequest.DoesNotExist:
        return None, Response(
            {"error": {"detail": _("Document request not found.")}},
            status=status.HTTP_404_NOT_FOUND,
        )

    if doc_request.status in (
        DocumentRequest.STATUS_PAID,
        DocumentRequest.STATUS_GENERATING,
        DocumentRequest.STATUS_COMPLETED,
    ):
        return None, Response(
            {"error": {"detail": _("This request has already been paid for.")}},
            status=status.HTTP_409_CONFLICT,
        )

    return doc_request, None
