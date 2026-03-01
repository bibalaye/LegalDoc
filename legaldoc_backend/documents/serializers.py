"""
Serializers for the Documents app.

Handles validation of wizard answers using the dynamic schema.
"""

import logging

from rest_framework import serializers

from .models import DocumentRequest, DocumentType, GeneratedDocument
from .wizard import WizardValidationError, validate_wizard_answers

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# DocumentType serializers
# --------------------------------------------------------------------------- #

class DocumentTypeSerializer(serializers.ModelSerializer):
    """Full serializer for a document type (includes questions schema)."""

    class Meta:
        model = DocumentType
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "applicable_law",
            "price",
            "questions_schema",
        ]


class DocumentTypeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for the document selection page (no schema)."""

    class Meta:
        model = DocumentType
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "applicable_law",
            "price",
        ]


# --------------------------------------------------------------------------- #
# DocumentRequest serializers
# --------------------------------------------------------------------------- #

class DocumentRequestCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a new document request.

    Validates the answers against the document type's questions schema.
    """

    document_type_slug = serializers.SlugField(write_only=True)

    class Meta:
        model = DocumentRequest
        fields = [
            "id",
            "session_key",
            "email",
            "document_type_slug",
            "answers",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]

    def validate_document_type_slug(self, value):
        """Resolve slug to a DocumentType instance."""
        try:
            doc_type = DocumentType.objects.get(slug=value, is_active=True)
        except DocumentType.DoesNotExist:
            raise serializers.ValidationError(
                f"No active document type found with slug '{value}'."
            )
        return doc_type

    def validate(self, attrs):
        """
        Cross-field validation:
        Validate the answers against the document type's questions schema.
        """
        doc_type = attrs.get("document_type_slug")
        answers = attrs.get("answers", {})

        if not isinstance(answers, dict):
            raise serializers.ValidationError(
                {"answers": "Answers must be a JSON object."}
            )

        # Validate answers against the wizard schema
        try:
            cleaned_answers = validate_wizard_answers(
                doc_type.questions_schema, answers
            )
        except WizardValidationError as exc:
            raise serializers.ValidationError({"answers": exc.errors})

        attrs["answers"] = cleaned_answers
        attrs["document_type"] = doc_type
        return attrs

    def create(self, validated_data):
        """Create the DocumentRequest with the resolved document_type."""
        # Remove the slug field — we've already resolved it to document_type
        validated_data.pop("document_type_slug", None)
        return super().create(validated_data)


class DocumentRequestSerializer(serializers.ModelSerializer):
    """Serializer for reading a document request (detail view)."""

    document_type_name = serializers.CharField(
        source="document_type.name",
        read_only=True,
    )
    document_type_slug = serializers.CharField(
        source="document_type.slug",
        read_only=True,
    )
    has_generated_document = serializers.SerializerMethodField()
    download_token = serializers.SerializerMethodField()

    class Meta:
        model = DocumentRequest
        fields = [
            "id",
            "session_key",
            "email",
            "document_type",
            "document_type_name",
            "document_type_slug",
            "answers",
            "status",
            "has_generated_document",
            "download_token",
            "created_at",
        ]
        read_only_fields = fields

    def get_has_generated_document(self, obj):
        return hasattr(obj, "generated_document")

    def get_download_token(self, obj):
        if hasattr(obj, "generated_document"):
            return str(obj.generated_document.download_token)
        return None


class DocumentRequestStatusSerializer(serializers.ModelSerializer):
    """Lightweight serializer for polling request status."""

    class Meta:
        model = DocumentRequest
        fields = ["id", "status", "created_at", "updated_at"]
        read_only_fields = fields


# --------------------------------------------------------------------------- #
# GeneratedDocument serializers
# --------------------------------------------------------------------------- #

class GeneratedDocumentSerializer(serializers.ModelSerializer):
    """Serializer for the generated document download info."""

    class Meta:
        model = GeneratedDocument
        fields = [
            "id",
            "download_token",
            "download_count",
            "expires_at",
            "created_at",
        ]
        read_only_fields = fields
