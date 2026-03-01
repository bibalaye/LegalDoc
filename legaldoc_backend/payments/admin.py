from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin for viewing payment records."""

    list_display = (
        "id",
        "document_request",
        "provider",
        "amount",
        "currency",
        "status",
        "created_at",
    )
    list_filter = ("provider", "status", "currency", "created_at")
    search_fields = ("provider_transaction_id", "document_request__email")
    readonly_fields = ("created_at", "updated_at", "raw_response")
    list_per_page = 25
    date_hierarchy = "created_at"

    fieldsets = (
        (None, {
            "fields": ("document_request", "provider", "status"),
        }),
        (_("Amount"), {
            "fields": ("amount", "currency"),
        }),
        (_("Provider Details"), {
            "fields": ("provider_transaction_id", "raw_response"),
            "classes": ("collapse",),
        }),
        (_("Timestamps"), {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )
