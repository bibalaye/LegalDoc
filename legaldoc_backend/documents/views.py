"""
API views for the Documents app.

Endpoints:
- GET  /api/documents/health/           → Health check
- GET  /api/documents/types/            → List active document types
- GET  /api/documents/types/<slug>/     → Detail with questions schema
- POST /api/documents/requests/         → Create a document request (wizard submit)
- GET  /api/documents/requests/<id>/    → Get request detail & status
- GET  /api/documents/requests/<id>/status/ → Poll request status (lightweight)
- GET  /api/documents/download/<uuid>/  → Download generated PDF
- POST /api/documents/requests/<id>/generate/ → Test: trigger generation (dev only)
"""

import logging

from django.conf import settings
from django.http import FileResponse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import DocumentRequest, DocumentType, GeneratedDocument
from .serializers import (
    DocumentRequestCreateSerializer,
    DocumentRequestSerializer,
    DocumentRequestStatusSerializer,
    DocumentTypeListSerializer,
    DocumentTypeSerializer,
    GeneratedDocumentSerializer,
)

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Health Check
# --------------------------------------------------------------------------- #

class HealthCheckView(APIView):
    """
    GET /api/documents/health/
    Simple health check endpoint.
    """

    def get(self, request):
        return Response(
            {"data": {"status": "ok", "service": "LegalDoc AI"}},
            status=status.HTTP_200_OK,
        )


# --------------------------------------------------------------------------- #
# Document Types
# --------------------------------------------------------------------------- #

class DocumentTypeListView(generics.ListAPIView):
    """
    GET /api/documents/types/
    Returns all active document types (lightweight, no schema).
    """

    queryset = DocumentType.objects.filter(is_active=True)
    serializer_class = DocumentTypeListSerializer
    pagination_class = None  # No pagination — 6 items max in V1


class DocumentTypeDetailView(generics.RetrieveAPIView):
    """
    GET /api/documents/types/<slug>/
    Returns a single document type with its full questions schema.
    """

    queryset = DocumentType.objects.filter(is_active=True)
    serializer_class = DocumentTypeSerializer
    lookup_field = "slug"


# --------------------------------------------------------------------------- #
# Document Requests (Wizard)
# --------------------------------------------------------------------------- #

class DocumentRequestCreateView(APIView):
    """
    POST /api/documents/requests/

    Submit wizard answers to create a new document request.

    Expected body:
    {
        "session_key": "abc123",
        "email": "user@example.com",
        "document_type_slug": "contrat_prestation",
        "answers": { ... }
    }

    Response format: { data, error? }
    """

    def post(self, request):
        serializer = DocumentRequestCreateSerializer(data=request.data)

        if not serializer.is_valid():
            logger.warning(
                "Invalid document request submission: %s",
                serializer.errors,
            )
            return Response(
                {"error": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        doc_request = serializer.save()

        logger.info(
            "Document request #%d created — type=%s, email=%s",
            doc_request.pk,
            doc_request.document_type.slug,
            doc_request.email,
        )

        # Return the created request
        response_serializer = DocumentRequestSerializer(doc_request)
        return Response(
            {"data": response_serializer.data},
            status=status.HTTP_201_CREATED,
        )


class DocumentRequestDetailView(APIView):
    """
    GET /api/documents/requests/<id>/

    Retrieve a document request by ID (identified by session_key).

    Query params:
    - session_key (required): The session key to authorize access.
    """

    def get(self, request, pk):
        session_key = request.query_params.get("session_key", "")

        if not session_key:
            return Response(
                {"error": {"session_key": _("session_key query parameter is required.")}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            doc_request = DocumentRequest.objects.select_related(
                "document_type"
            ).get(pk=pk, session_key=session_key)
        except DocumentRequest.DoesNotExist:
            return Response(
                {"error": {"detail": _("Document request not found.")}},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = DocumentRequestSerializer(doc_request)
        return Response(
            {"data": serializer.data},
            status=status.HTTP_200_OK,
        )


class DocumentRequestStatusView(APIView):
    """
    GET /api/documents/requests/<id>/status/

    Lightweight endpoint for polling request status.
    The frontend uses this to check when generation is complete.

    Query params:
    - session_key (required)
    """

    def get(self, request, pk):
        session_key = request.query_params.get("session_key", "")

        if not session_key:
            return Response(
                {"error": {"session_key": _("session_key query parameter is required.")}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            doc_request = DocumentRequest.objects.only(
                "id", "status", "created_at", "updated_at"
            ).get(pk=pk, session_key=session_key)
        except DocumentRequest.DoesNotExist:
            return Response(
                {"error": {"detail": _("Document request not found.")}},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = DocumentRequestStatusSerializer(doc_request)
        return Response(
            {"data": serializer.data},
            status=status.HTTP_200_OK,
        )


class UserDocumentRequestsView(APIView):
    """
    GET /api/documents/requests/mine/

    List all document requests for a given session_key.
    This allows the user to see their request history.

    Query params:
    - session_key (required)
    """

    def get(self, request):
        session_key = request.query_params.get("session_key", "")

        if not session_key:
            return Response(
                {"error": {"session_key": _("session_key query parameter is required.")}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        doc_requests = (
            DocumentRequest.objects
            .filter(session_key=session_key)
            .select_related("document_type")
            .order_by("-created_at")
        )

        serializer = DocumentRequestSerializer(doc_requests, many=True)
        return Response(
            {"data": serializer.data},
            status=status.HTTP_200_OK,
        )


# --------------------------------------------------------------------------- #
# Download
# --------------------------------------------------------------------------- #

class DownloadDocumentView(APIView):
    """
    GET /api/documents/download/<uuid:token>/

    Download a generated PDF document by its unique token.
    The token expires 72 hours after generation.
    """

    def get(self, request, token):
        try:
            generated_doc = GeneratedDocument.objects.select_related(
                "request__document_type"
            ).get(download_token=token)
        except GeneratedDocument.DoesNotExist:
            return Response(
                {"error": {"detail": _("Document not found or invalid token.")}},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check expiration
        if timezone.now() > generated_doc.expires_at:
            return Response(
                {"error": {"detail": _("Download link has expired.")}},
                status=status.HTTP_410_GONE,
            )

        # Check file exists
        if not generated_doc.pdf_file:
            return Response(
                {"error": {"detail": _("PDF file not found.")}},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Increment download count
        generated_doc.download_count += 1
        generated_doc.save(update_fields=["download_count", "updated_at"])

        logger.info(
            "Document downloaded — token=%s, count=%d",
            token,
            generated_doc.download_count,
        )

        # Serve the PDF
        filename = (
            f"LegalDoc_{generated_doc.request.document_type.slug}"
            f"_{generated_doc.request.pk}.pdf"
        )
        return FileResponse(
            generated_doc.pdf_file.open("rb"),
            content_type="application/pdf",
            as_attachment=True,
            filename=filename,
        )


# --------------------------------------------------------------------------- #
# Test generation endpoint (dev only)
# --------------------------------------------------------------------------- #

class GenerateDocumentTestView(APIView):
    """
    POST /api/documents/requests/<id>/generate/

    DEV ONLY: Manually trigger document generation for testing
    without going through the payment flow.

    In production, generation is triggered by payment webhooks (S4/S5).
    """

    def post(self, request, pk):
        if not settings.DEBUG:
            return Response(
                {"error": {"detail": "This endpoint is only available in DEBUG mode."}},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            doc_request = DocumentRequest.objects.get(pk=pk)
        except DocumentRequest.DoesNotExist:
            return Response(
                {"error": {"detail": _("Document request not found.")}},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check if already completed
        if doc_request.status == DocumentRequest.STATUS_COMPLETED:
            return Response(
                {"error": {"detail": _("Document already generated.")}},
                status=status.HTTP_409_CONFLICT,
            )

        # Trigger generation (synchronous in dev for easier debugging)
        from .tasks import generate_document_task

        logger.info("DEV: Triggering generation for request #%d", pk)
        try:
            # En EAGER MODE = True, celà s'exécute de façon synchrone !
            # Et les exceptions de type Retry ou autres remontent.
            result = generate_document_task.delay(pk)
            
            return Response(
                {"data": {"status": "started/eager", "taskId": getattr(result, "id", None)}},
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.exception("DEV: Exception synchronously caught during generative step")
            doc_request.status = DocumentRequest.STATUS_FAILED
            doc_request.save(update_fields=["status", "updated_at"])
            return Response(
                {"error": {"detail": str(e)}},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
