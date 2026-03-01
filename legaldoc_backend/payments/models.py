"""
Models for the Payments app — LegalDoc AI.

Tracks payment transactions from Stripe and PayDunya.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

from documents.models import BaseModel, DocumentRequest


class Payment(BaseModel):
    """
    Payment record associated with a document request.

    Supports both Stripe (EU) and PayDunya (Africa) gateways.
    """

    PROVIDER_STRIPE = "stripe"
    PROVIDER_PAYDUNYA = "paydunya"

    PROVIDER_CHOICES = [
        (PROVIDER_STRIPE, _("Stripe")),
        (PROVIDER_PAYDUNYA, _("PayDunya")),
    ]

    STATUS_PENDING = "pending"
    STATUS_SUCCEEDED = "succeeded"
    STATUS_FAILED = "failed"
    STATUS_REFUNDED = "refunded"

    STATUS_CHOICES = [
        (STATUS_PENDING, _("En attente")),
        (STATUS_SUCCEEDED, _("Réussi")),
        (STATUS_FAILED, _("Échoué")),
        (STATUS_REFUNDED, _("Remboursé")),
    ]

    document_request = models.ForeignKey(
        DocumentRequest,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name=_("document request"),
    )
    provider = models.CharField(
        _("payment provider"),
        max_length=20,
        choices=PROVIDER_CHOICES,
    )
    provider_transaction_id = models.CharField(
        _("provider transaction ID"),
        max_length=200,
        blank=True,
        default="",
        db_index=True,
    )
    amount = models.DecimalField(
        _("amount"),
        max_digits=10,
        decimal_places=2,
    )
    currency = models.CharField(
        _("currency"),
        max_length=5,
        default="EUR",
    )
    status = models.CharField(
        _("status"),
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    raw_response = models.JSONField(
        _("raw provider response"),
        blank=True,
        null=True,
        help_text=_("Full response from the payment provider for debugging."),
    )

    class Meta:
        verbose_name = _("payment")
        verbose_name_plural = _("payments")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["provider", "status"]),
        ]

    def __str__(self):
        return (
            f"Payment #{self.pk} — {self.provider} "
            f"({self.amount} {self.currency}) [{self.status}]"
        )
