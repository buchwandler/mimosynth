"""Resolved local configuration for MiMo synthesis."""

from __future__ import annotations

import math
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
        for name, value in (
            ("connect_timeout", self.connect_timeout),
            ("read_timeout", self.read_timeout),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value <= 0
            ):
                raise ConfigurationError(f"{name} must be a finite number greater than zero")
        if (
            isinstance(self.max_retries, bool)
            or not isinstance(self.max_retries, int)
            or self.max_retries < 0
        ):
            raise ConfigurationError("max_retries must be a non-negative integer")
        if (
            isinstance(self.retry_backoff, bool)
            or not isinstance(self.retry_backoff, (int, float))
            or not math.isfinite(self.retry_backoff)
            or self.retry_backoff < 0
        ):
            raise ConfigurationError("retry_backoff must be a finite non-negative number")
        if self.instruction is not None and (
            not isinstance(self.instruction, str) or not self.instruction.strip()
        ):
            raise ConfigurationError("instruction must be a non-empty string when supplied")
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
