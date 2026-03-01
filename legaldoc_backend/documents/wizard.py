"""
Wizard validation logic for LegalDoc AI.

Validates user answers against the questions_schema of a DocumentType.
Each question type (text, textarea, select, date, number, boolean) has
its own validation rules.
"""

import logging
from datetime import date
from typing import Any

from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Errors
# --------------------------------------------------------------------------- #

class WizardValidationError(Exception):
    """Raised when wizard answers fail validation."""

    def __init__(self, errors: dict):
        self.errors = errors
        super().__init__(str(errors))


# --------------------------------------------------------------------------- #
# Per-field validators
# --------------------------------------------------------------------------- #

def _validate_text(question: dict, value: Any) -> str | None:
    """Validate a text or textarea field."""
    if value is None or value == "":
        if question.get("required", False):
            return _("This field is required.")
        return None

    if not isinstance(value, str):
        return _("This field must be a text value.")
    
    value = value.strip()
    max_length = question.get("max_length", 5000)
    if len(value) > max_length:
        return _("This field must not exceed %(max)d characters.") % {"max": max_length}
    return None


def _validate_select(question: dict, value: Any) -> str | None:
    """Validate a select dropdown — value must be in the allowed options."""
    options = question.get("options", [])
    if not value and question.get("required", False):
        return _("This field is required.")
    if value and value not in options:
        return _("Invalid selection. Allowed values: %(options)s") % {
            "options": ", ".join(options)
        }
    return None


def _validate_number(question: dict, value: Any) -> str | None:
    """Validate a numeric field."""
    if value is None or value == "":
        if question.get("required", False):
            return _("This field is required.")
        return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return _("This field must be a number.")
    if num < 0:
        return _("This field must be a positive number.")
    return None


def _validate_date(question: dict, value: Any) -> str | None:
    """Validate a date field (expected format: YYYY-MM-DD)."""
    if not value:
        if question.get("required", False):
            return _("This field is required.")
        return None
    if not isinstance(value, str):
        return _("Date must be in YYYY-MM-DD format.")
    try:
        date.fromisoformat(value)
    except ValueError:
        return _("Invalid date. Use the format YYYY-MM-DD.")
    return None


def _validate_boolean(question: dict, value: Any) -> str | None:
    """Validate a boolean field."""
    if value is None:
        # Booleans default to their schema default or False
        return None
    if not isinstance(value, bool):
        return _("This field must be true or false.")
    return None


# Map question types to their validators
_VALIDATORS = {
    "text": _validate_text,
    "textarea": _validate_text,
    "select": _validate_select,
    "number": _validate_number,
    "date": _validate_date,
    "boolean": _validate_boolean,
}


# --------------------------------------------------------------------------- #
# Main validation function
# --------------------------------------------------------------------------- #

def validate_wizard_answers(questions_schema: dict, answers: dict) -> dict:
    """
    Validate answers against a document type's questions_schema.

    Args:
        questions_schema: The JSON schema from DocumentType.questions_schema
        answers: The user-submitted answers dict (question_id -> value)

    Returns:
        A cleaned/normalized copy of the answers dict.

    Raises:
        WizardValidationError: If any answers fail validation, with a dict
            mapping question IDs to error messages.
    """
    errors: dict[str, str] = {}
    cleaned: dict[str, Any] = {}
    all_question_ids: set[str] = set()

    steps = questions_schema.get("steps", [])

    for step in steps:
        questions = step.get("questions", [])
        for question in questions:
            q_id = question.get("id")
            if not q_id:
                continue

            all_question_ids.add(q_id)
            q_type = question.get("type", "text")
            value = answers.get(q_id)

            # Apply default if value is missing and a default exists
            if value is None and "default" in question:
                value = question["default"]

            # Get the appropriate validator
            validator = _VALIDATORS.get(q_type, _validate_text)
            error = validator(question, value)

            if error:
                errors[q_id] = str(error)
            else:
                # Normalize the value
                if q_type in ("text", "textarea") and isinstance(value, str):
                    cleaned[q_id] = value.strip()
                elif q_type == "number" and value is not None and value != "":
                    try:
                        cleaned[q_id] = float(value)
                    except (TypeError, ValueError):
                        cleaned[q_id] = value
                elif q_type == "boolean":
                    cleaned[q_id] = value if value is not None else question.get("default", False)
                else:
                    cleaned[q_id] = value if value is not None else ""

    if errors:
        raise WizardValidationError(errors)

    return cleaned


def get_required_question_ids(questions_schema: dict) -> set[str]:
    """
    Extract all required question IDs from a schema.

    Useful for quick pre-checks before running full validation.
    """
    required_ids = set()
    for step in questions_schema.get("steps", []):
        for question in step.get("questions", []):
            if question.get("required", False):
                required_ids.add(question["id"])
    return required_ids
