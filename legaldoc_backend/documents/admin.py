from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import DocumentRequest, DocumentType, GeneratedDocument


# --------------------------------------------------------------------------- #
# DocumentType
# --------------------------------------------------------------------------- #

@admin.register(DocumentType)
class DocumentTypeAdmin(admin.ModelAdmin):
    """Admin for managing legal document types and their wizard schemas."""

    list_display = ("name", "slug", "applicable_law", "price", "is_active", "created_at")
    list_filter = ("applicable_law", "is_active")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (None, {
            "fields": ("name", "slug", "description"),
        }),
        (_("Legal & Pricing"), {
            "fields": ("applicable_law", "price", "is_active"),
        }),
        (_("Wizard Configuration"), {
            "fields": ("questions_schema",),
            "description": _(
                "JSON schema defining the wizard steps and questions. "
                "See legaldoc.md for the expected format."
            ),
        }),
        (_("Timestamps"), {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )


# --------------------------------------------------------------------------- #
# DocumentRequest
# --------------------------------------------------------------------------- #

@admin.register(DocumentRequest)
class DocumentRequestAdmin(admin.ModelAdmin):
    """Admin for viewing document generation requests."""

    list_display = (
        "id",
        "document_type",
        "email",
        "status",
        "payment_intent_id",
        "created_at",
    )
    list_filter = ("status", "document_type", "created_at")
    search_fields = ("email", "session_key", "payment_intent_id")
    readonly_fields = ("created_at", "updated_at", "session_key", "answers")
    list_per_page = 25
    date_hierarchy = "created_at"

    fieldsets = (
        (None, {
            "fields": ("document_type", "email", "session_key", "status"),
        }),
        (_("Wizard Data"), {
            "fields": ("answers",),
            "classes": ("collapse",),
        }),
        (_("Payment"), {
            "fields": ("payment_intent_id",),
        }),
        (_("Timestamps"), {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )


# --------------------------------------------------------------------------- #
# GeneratedDocument
# --------------------------------------------------------------------------- #

@admin.register(GeneratedDocument)
class GeneratedDocumentAdmin(admin.ModelAdmin):
    """Admin for viewing generated PDF documents."""

    list_display = (
        "id",
        "request",
        "download_token",
        "download_count",
        "expires_at",
        "created_at",
    )
    list_filter = ("created_at",)
    search_fields = ("download_token", "request__email")
    readonly_fields = ("created_at", "updated_at", "download_token", "ai_content")
    list_per_page = 25

    fieldsets = (
        (None, {
            "fields": ("request", "pdf_file"),
        }),
        (_("Download"), {
            "fields": ("download_token", "download_count", "expires_at"),
        }),
        (_("AI Content"), {
            "fields": ("ai_content",),
            "classes": ("collapse",),
        }),
        (_("Timestamps"), {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )
