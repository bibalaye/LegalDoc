"""
AI Service for legal document generation — LegalDoc AI.

Supports multiple models (ADR-014):
  - OpenAI GPT-4o  : best quality for legal content
  - Google Gemini Flash : cost-effective alternative
  - Groq : Free ultra-fast inference (LlaMA 3 / Mixtral)
  - Grok (xAI) : Elon Musk's AI

The model is selected via the AI_MODEL env var:
  - AI_MODEL=gpt-4o       (default)
  - AI_MODEL=gemini-flash
  - AI_MODEL=groq
  - AI_MODEL=grok
"""

import logging
from abc import ABC, abstractmethod

from django.conf import settings

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Abstract interface
# --------------------------------------------------------------------------- #

class AIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate text from a prompt. Returns the generated content."""
        ...


# --------------------------------------------------------------------------- #
# OpenAI GPT-4o provider
# --------------------------------------------------------------------------- #

class OpenAIProvider(AIProvider):
    """OpenAI GPT-4o provider via the openai Python SDK."""

    def __init__(self):
        import openai
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"

    def generate(self, prompt: str) -> str:
        logger.info("Calling OpenAI %s (prompt length: %d chars)", self.model, len(prompt))

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=4000,
            temperature=0.2,
            timeout=30,
        )

        content = response.choices[0].message.content
        logger.info(
            "OpenAI response received — %d chars, usage: %s",
            len(content),
            response.usage,
        )
        return content


# --------------------------------------------------------------------------- #
# Google Gemini Flash provider
# --------------------------------------------------------------------------- #

class GeminiFlashProvider(AIProvider):
    """Google Gemini Flash provider via the google-genai SDK."""

    def __init__(self):
        from google import genai
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = "gemini-2.0-flash"

    def generate(self, prompt: str) -> str:
        logger.info("Calling Gemini %s (prompt length: %d chars)", self.model, len(prompt))

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={
                "temperature": 0.2,
                "max_output_tokens": 4000,
            },
        )

        content = response.text
        logger.info("Gemini response received — %d chars", len(content))
        return content


# --------------------------------------------------------------------------- #
# Groq Provider (Gratuit, Ultra-rapide pour Dev)
# --------------------------------------------------------------------------- #

class GroqProvider(AIProvider):
    """Groq API using the OpenAI compatible Python SDK."""

    def __init__(self):
        import openai
        import os
        # LLaMA 3 8B or 70B, or Mixtral are available for free on Groq
        self.model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
        self.client = openai.OpenAI(
            api_key=os.environ.get("GROQ_API_KEY", getattr(settings, "GROK_API_KEY", "")), # fallback to grok key for typo
            base_url="https://api.groq.com/openai/v1"
        )

    def generate(self, prompt: str) -> str:
        logger.info("Calling Groq %s (prompt length: %d chars)", self.model, len(prompt))

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=4000,
            temperature=0.2,
            timeout=30,
        )

        content = response.choices[0].message.content
        logger.info("Groq response received — %d chars", len(content))
        return content


# --------------------------------------------------------------------------- #
# Grok (xAI) Provider
# --------------------------------------------------------------------------- #

class GrokProvider(AIProvider):
    """xAI (Grok) API using the OpenAI compatible endpoint."""

    def __init__(self):
        import openai
        import os
        self.model = "grok-beta"
        self.client = openai.OpenAI(
            api_key=getattr(settings, "GROK_API_KEY", ""),
            base_url="https://api.x.ai/v1"
        )

    def generate(self, prompt: str) -> str:
        logger.info("Calling xAI %s (prompt length: %d chars)", self.model, len(prompt))

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=4000,
            temperature=0.2,
            timeout=30,
        )

        content = response.choices[0].message.content
        logger.info("xAI response received — %d chars", len(content))
        return content


# --------------------------------------------------------------------------- #
# Factory
# --------------------------------------------------------------------------- #

_PROVIDERS = {
    "gpt-4o": OpenAIProvider,
    "gemini-flash": GeminiFlashProvider,
    "groq": GroqProvider,
    "grok": GrokProvider,
}


def get_ai_provider() -> AIProvider:
    """
    Get the configured AI provider based on the AI_MODEL setting.

    Returns an instance of the appropriate provider.
    Falls back to OpenAI GPT-4o if the setting is missing or invalid.
    """
    import os
    model = os.environ.get("AI_MODEL", "gpt-4o")

    provider_class = _PROVIDERS.get(model)
    if provider_class is None:
        logger.warning(
            "Unknown AI_MODEL '%s', falling back to gpt-4o. "
            "Valid options: %s",
            model,
            ", ".join(_PROVIDERS.keys()),
        )
        provider_class = OpenAIProvider

    logger.info("Using AI provider: %s", model)
    return provider_class()


def generate_legal_document(prompt: str) -> str:
    """
    Generate a legal document from a prompt using the configured AI provider.

    This is the main entry point for AI generation.

    Args:
        prompt: The complete prompt (system + document-specific + answers)

    Returns:
        The generated legal document text.

    Raises:
        Exception: If the AI provider fails (caller should handle).
    """
    provider = get_ai_provider()
    return provider.generate(prompt)
