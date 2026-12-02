"""Static and optional remote discovery for MiMo TTS models."""

from __future__ import annotations

from dataclasses import dataclass

from .constants import (
    PRESET_MODEL,
    PRESET_VOICES,
    TTS_MODELS,
    VOICE_CLONE_MODEL,
    VOICE_DESIGN_MODEL,
)


@dataclass(frozen=True, slots=True)
class VoiceCapabilities:
    name: str
    language: str
    gender: str


@dataclass(frozen=True, slots=True)
class ModelCapabilities:
    model_id: str
    voices: tuple[str, ...]
    voice_details: tuple[VoiceCapabilities, ...]
    supports_reference_voice: bool
    supports_voice_design: bool
    context_tokens: int | None = 8192


@dataclass(frozen=True, slots=True)
class ModelDiscoveryResult:
    models: tuple[ModelCapabilities, ...]
    source: str
    remote_model_ids: tuple[str, ...] = ()


_VOICE_DETAILS = (
    VoiceCapabilities("冰糖", "zh", "female"),
    VoiceCapabilities("茉莉", "zh", "female"),
    VoiceCapabilities("苏打", "zh", "male"),
    VoiceCapabilities("白桦", "zh", "male"),
    VoiceCapabilities("Mia", "en", "female"),
    VoiceCapabilities("Chloe", "en", "female"),
    VoiceCapabilities("Milo", "en", "male"),
    VoiceCapabilities("Dean", "en", "male"),
)


def known_models() -> tuple[ModelCapabilities, ...]:
    return (
        ModelCapabilities(
            model_id=PRESET_MODEL,
            voices=PRESET_VOICES,
            voice_details=_VOICE_DETAILS,
            supports_reference_voice=False,
            supports_voice_design=False,
        ),
        ModelCapabilities(
            model_id=VOICE_CLONE_MODEL,
            voices=(),
            voice_details=(),
            supports_reference_voice=True,
            supports_voice_design=False,
        ),
        ModelCapabilities(
            model_id=VOICE_DESIGN_MODEL,
            voices=(),
            voice_details=(),
            supports_reference_voice=False,
            supports_voice_design=True,
        ),
    )


def discover_models(
    *, client: object | None = None, verify_remote: bool = False
) -> ModelDiscoveryResult:
    """Return known TTS capabilities; optionally verify model IDs against `/models`."""
    if not verify_remote:
        return ModelDiscoveryResult(models=known_models(), source="mimosynth.static")
    if client is None or not hasattr(client, "list_models"):
        raise TypeError("verify_remote=True requires a MimoClient-compatible client")
    remote_ids = tuple(sorted(str(item) for item in client.list_models()))
    present = tuple(item for item in known_models() if item.model_id in remote_ids)
    return ModelDiscoveryResult(
        models=present,
        source="mimo./v1/models",
        remote_model_ids=remote_ids,
    )


def supports_model(model_id: str) -> bool:
    return model_id in TTS_MODELS
