"""Typed errors for MiMo synthesis and transport failures."""

from __future__ import annotations

from collections.abc import Mapping


class MimoSynthError(Exception):
    """Base exception carrying only safe, non-secret diagnostic metadata."""

    def __init__(
        self,
        message: str = "",
        *,
        stage: str | None = None,
        details: Mapping[str, object] | None = None,
        status_code: int | None = None,
        request_id: str | None = None,
    ) -> None:
        super().__init__(message)
        self.stage = stage
        self.details = dict(details or {})
        self.status_code = status_code
        self.request_id = request_id


class ConfigurationError(MimoSynthError, ValueError):
    """Invalid local configuration."""


class InvalidRequestError(MimoSynthError, ValueError):
    """Invalid caller-provided synthesis request."""


class EmptyTextError(InvalidRequestError):
    """Synthesis text is empty."""


class InvalidModelError(InvalidRequestError):
    """The selected model is not a supported MiMo TTS model."""


class InvalidVoiceError(InvalidRequestError):
    """The selected preset/reference voice is invalid."""


class UnsupportedFeatureError(InvalidRequestError):
    """A requested feature is intentionally unsupported by this package version."""


class AuthenticationError(MimoSynthError):
    """Missing or rejected API credentials."""


class BillingError(MimoSynthError):
    """Provider rejected the request for billing or credit reasons."""


class RateLimitError(MimoSynthError):
    """MiMo rejected the request due to rate limiting."""


class ServiceUnavailableError(MimoSynthError):
    """MiMo could not be reached or returned a retryable service failure."""


class BackendError(MimoSynthError):
    """MiMo returned an invalid response or non-retryable backend failure."""


class SynthesisInputTooLongError(InvalidRequestError):
    """Provider rejected the request as exceeding model/context capacity."""
