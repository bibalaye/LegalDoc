"""
Models for the Documents app — LegalDoc AI.

Three models:
- DocumentType  : definition of a legal document template
- DocumentRequest : a user's request to generate a document
- GeneratedDocument : the generated PDF with download token
"""

import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _


# --------------------------------------------------------------------------- #
# Abstract base
# --------------------------------------------------------------------------- #

class BaseModel(models.Model):
    """Abstract base model with audit timestamps."""

    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        abstract = True


# --------------------------------------------------------------------------- #
# DocumentType
# --------------------------------------------------------------------------- #

class DocumentType(BaseModel):
    """
    Definition of a legal document type.

    The wizard questions are stored as a JSON schema in `questions_schema`.
    Adding a new document type = adding a row in the DB, no code change needed.
    """

    LAW_OHADA = "OHADA"
    LAW_FR = "FR"
    LAW_BOTH = "BOTH"
    LAW_UEMOA = "UEMOA"

    LAW_CHOICES = [
        (LAW_OHADA, _("Droit OHADA")),
        (LAW_FR, _("Droit français")),
        (LAW_BOTH, _("OHADA + Droit français")),
        (LAW_UEMOA, _("Droit français / UEMOA")),
    ]

    name = models.CharField(_("name"), max_length=100)
    slug = models.SlugField(_("slug"), unique=True, db_index=True)
    description = models.TextField(_("description"), blank=True)
    applicable_law = models.CharField(
        _("applicable law"),
        max_length=50,
        choices=LAW_CHOICES,
        default=LAW_BOTH,
    )
    price = models.DecimalField(
        _("price"),
        max_digits=6,
        decimal_places=2,
        default=4.90,
    )
    is_active = models.BooleanField(_("active"), default=True)
    questions_schema = models.JSONField(
        _("questions schema"),
        help_text=_("JSON schema defining the wizard questions for this document type."),
    )

    class Meta:
        verbose_name = _("document type")
        verbose_name_plural = _("document types")
        ordering = ["name"]

    def __str__(self):
        return self.name


# --------------------------------------------------------------------------- #
# DocumentRequest
# --------------------------------------------------------------------------- #

class DocumentRequest(BaseModel):
    """
    A user's request to generate a legal document.

    In V1, no account is required — identification via session_key + email.
    """

    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_GENERATING = "generating"
    STATUS_COMPLETED = "completed"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = [
        (STATUS_PENDING, _("En attente de paiement")),
        (STATUS_PAID, _("Payé")),
        (STATUS_GENERATING, _("En cours de génération")),
        (STATUS_COMPLETED, _("Terminé")),
        (STATUS_FAILED, _("Échoué")),
    ]

    session_key = models.CharField(
        _("session key"),
        max_length=100,
        db_index=True,
    )
    email = models.EmailField(_("email"))
    document_type = models.ForeignKey(
        DocumentType,
        on_delete=models.PROTECT,
        related_name="requests",
        verbose_name=_("document type"),
    )
    answers = models.JSONField(
        _("wizard answers"),
        help_text=_("JSON object containing the user's answers to the wizard questions."),
    )
    status = models.CharField(
        _("status"),
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    payment_intent_id = models.CharField(
        _("payment intent ID"),
        max_length=200,
        blank=True,
        default="",
    )

    class Meta:
        verbose_name = _("document request")
        verbose_name_plural = _("document requests")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["session_key", "status"]),
        ]

    def __str__(self):
        return f"Request #{self.pk} — {self.document_type.name} ({self.status})"


# --------------------------------------------------------------------------- #
# GeneratedDocument
# --------------------------------------------------------------------------- #

class GeneratedDocument(BaseModel):
    """
    The final generated PDF document.

    Download is secured via a UUID token with a 72-hour expiration.
    """

    request = models.OneToOneField(
        DocumentRequest,
        on_delete=models.CASCADE,
        related_name="generated_document",
        verbose_name=_("document request"),
    )
    pdf_file = models.FileField(
        _("PDF file"),
        upload_to="documents/%Y/%m/",
    )
    download_token = models.UUIDField(
        _("download token"),
        default=uuid.uuid4,
        unique=True,
        db_index=True,
    )
    download_count = models.IntegerField(
        _("download count"),
        default=0,
    )
    expires_at = models.DateTimeField(
        _("expires at"),
        help_text=_("Download link expiration date (72 hours after generation)."),
    )
    ai_content = models.TextField(
        _("AI-generated content"),
        help_text=_("Raw text content generated by the AI model."),
    )

    class Meta:
        verbose_name = _("generated document")
        verbose_name_plural = _("generated documents")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Doc #{self.pk} — {self.request.document_type.name} ({self.download_token})"
