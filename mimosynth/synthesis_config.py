"""Resolved local configuration for MiMo synthesis."""

from __future__ import annotations

from dataclasses import dataclass

from .constants import DEFAULT_BASE_URL, PRESET_MODEL, PRESET_VOICES, TTS_MODELS
from .exceptions import ConfigurationError, InvalidModelError, InvalidVoiceError


@dataclass(frozen=True, slots=True)
class SynthesisConfig:
    """Session-level defaults. API credentials are deliberately not stored here."""

    model: str = PRESET_MODEL
    voice: str | None = None
    instruction: str | None = None
    base_url: str = DEFAULT_BASE_URL
    connect_timeout: float = 10.0
    read_timeout: float = 120.0
    max_retries: int = 3
    retry_backoff: float = 0.5

    def __post_init__(self) -> None:
        if self.model not in TTS_MODELS:
            raise InvalidModelError(
                f"unsupported MiMo TTS model {self.model!r}; choose one of {', '.join(TTS_MODELS)}"
            )
        if not isinstance(self.base_url, str) or not self.base_url.strip():
            raise ConfigurationError("base_url must be a non-empty string")
        object.__setattr__(self, "base_url", self.base_url.rstrip("/"))
        if self.connect_timeout <= 0 or self.read_timeout <= 0:
            raise ConfigurationError("timeouts must be greater than zero")
        if isinstance(self.max_retries, bool) or self.max_retries < 0:
            raise ConfigurationError("max_retries must be a non-negative integer")
        if self.retry_backoff < 0:
            raise ConfigurationError("retry_backoff must be non-negative")
        if self.instruction is not None and not self.instruction.strip():
            raise ConfigurationError("instruction must be non-empty when supplied")
        if (
            self.model == PRESET_MODEL
            and self.voice is not None
            and self.voice not in PRESET_VOICES
        ):
            raise InvalidVoiceError(f"unknown MiMo preset voice: {self.voice!r}")
        if self.model != PRESET_MODEL and self.voice is not None:
            raise InvalidVoiceError(
                "session-level named voice is only valid for mimo-v2.5-tts; "
                "voice cloning uses ReferenceAudio per request"
            )
