"""Public request/result types for request-centric synthesis."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .exceptions import EmptyTextError, InvalidRequestError
from .reference_audio import ReferenceAudio

VoiceConditioning = str | ReferenceAudio | None


@dataclass(frozen=True, slots=True)
class SynthesisRequest:
    """One caller-prepared, atomic text-to-speech request."""

    id: str
    text: str
    language: str
    voice: VoiceConditioning = None
    instruction: str | None = None
    voice_description: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise InvalidRequestError("synthesis request id must be a non-empty string")
        if not isinstance(self.text, str):
            raise InvalidRequestError("synthesis request text must be a string")
        if not self.text.strip():
            raise EmptyTextError("synthesis text must contain non-whitespace characters")
        if not isinstance(self.language, str) or not self.language.strip():
            raise InvalidRequestError("language must be a non-empty string")
        for name, value in (
            ("instruction", self.instruction),
            ("voice_description", self.voice_description),
        ):
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise InvalidRequestError(f"{name} must be a non-empty string when supplied")


@dataclass(frozen=True, slots=True)
class RequestMeasure:
    """Best-effort request measurement; MiMo does not expose an exact tokenizer API."""

    fits: bool | None
    amount: int
    maximum: int | None
    unit: str
    source: str


@dataclass(frozen=True, slots=True)
class RenderedSegment:
    """One decoded mono floating-point waveform returned by MiMo."""

    id: str
    audio: np.ndarray
    sample_rate: int
    language: str
    voice: str
    model_id: str
    diagnostics: tuple[str, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)
