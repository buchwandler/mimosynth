"""Secret-free stable identity for one MiMo synthesis request."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any

from .constants import PRESET_MODEL, VOICE_CLONE_MODEL, VOICE_DESIGN_MODEL
from .reference_audio import ReferenceAudio
from .synthesis_config import SynthesisConfig
from .synthesis_types import SynthesisRequest


def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class SynthesisIdentity:
    package_version: str
    provider: str
    base_url: str
    model_id: str
    language: str
    voice: str
    instruction_sha256: str | None
    voice_description_sha256: str | None
    text_sha256: str
    protocol: str = "mimo-chat-completions-tts-v1"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def cache_key(self) -> str:
        raw = json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_synthesis_identity(
    config: SynthesisConfig, request: SynthesisRequest, *, base_url: str | None = None
) -> SynthesisIdentity:
    from . import __version__

    voice = request.voice
    if config.model == PRESET_MODEL:
        voice_identity = str(voice or config.voice or "mimo_default")
    elif config.model == VOICE_CLONE_MODEL and isinstance(voice, ReferenceAudio):
        voice_identity = f"reference:sha256:{voice.fingerprint}"
    elif config.model == VOICE_DESIGN_MODEL:
        voice_identity = "designed"
    else:
        voice_identity = ""
    instruction = request.instruction if request.instruction is not None else config.instruction
    return SynthesisIdentity(
        package_version=__version__,
        provider="xiaomi-mimo",
        base_url=base_url if base_url is not None else config.base_url,
        model_id=config.model,
        language=request.language,
        voice=voice_identity,
        instruction_sha256=_sha256_text(instruction) if instruction else None,
        voice_description_sha256=(
            _sha256_text(request.voice_description) if request.voice_description else None
        ),
        text_sha256=_sha256_text(request.text),
    )
