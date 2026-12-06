"""Request-centric MiMo TTS synthesizer."""

from __future__ import annotations

import base64
import binascii
import io
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

from .client import MimoClient
from .constants import (
    PRESET_MODEL,
    PRESET_VOICES,
    SAMPLE_RATE,
    VOICE_CLONE_MODEL,
    VOICE_DESIGN_MODEL,
)
from .exceptions import (
    BackendError,
    InvalidRequestError,
    InvalidVoiceError,
    UnsupportedFeatureError,
)
from .reference_audio import ReferenceAudio
from .synthesis_config import SynthesisConfig
from .synthesis_identity import build_synthesis_identity
from .synthesis_types import RenderedSegment, RequestMeasure, SynthesisRequest


class MimoSynthesizer:
    """Synthesize atomic prepared text through the MiMo-V2.5-TTS API."""

    def __init__(
        self,
        config: SynthesisConfig | None = None,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        profile: str | None = None,
        config_path: str | Path | None = None,
        client: MimoClient | None = None,
    ) -> None:
        self.config = config or SynthesisConfig()
        self._owns_client = client is None
        self._config_path = config_path
        self._client = client or MimoClient(
            api_key=api_key,
            base_url=base_url,
            profile=profile,
            config_path=config_path,
            legacy_base_url=self.config.base_url,
            connect_timeout=self.config.connect_timeout,
            read_timeout=self.config.read_timeout,
            max_retries=self.config.max_retries,
            retry_backoff=self.config.retry_backoff,
        )

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> MimoSynthesizer:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def measure_request(self, request: SynthesisRequest) -> RequestMeasure:
        """Return a conservative local measurement without claiming exact token fit."""
        return RequestMeasure(
            fits=None,
            amount=len(request.text),
            maximum=None,
            unit="characters",
            source="mimosynth.local_text_length",
        )

    def synthesize(self, request: SynthesisRequest) -> RenderedSegment:
        if self.config.model == VOICE_CLONE_MODEL and isinstance(request.voice, str):
            request = replace(
                request,
                voice=ReferenceAudio.from_config(request.voice, config_path=self._config_path),
            )
        payload, resolved_voice = self._build_payload(request)
        response = self._client.create_speech(payload)
        audio_bytes, response_metadata = _extract_audio_response(response)
        audio, sample_rate = _decode_wav(audio_bytes)
        identity = build_synthesis_identity(
            self.config, request, base_url=getattr(self._client, "base_url", self.config.base_url)
        )
        metadata: dict[str, Any] = {
            "provider": "xiaomi-mimo",
            "provider_model": response.get("model", self.config.model),
            "completion_id": response.get("id"),
            "audio_response_id": response_metadata.get("id"),
            "finish_reason": response_metadata.get("finish_reason"),
            "usage": response.get("usage"),
            "synthesis_identity": identity.to_dict(),
            "synthesis_cache_key": identity.cache_key,
        }
        return RenderedSegment(
            id=request.id,
            audio=audio,
            sample_rate=sample_rate,
            language=request.language,
            voice=resolved_voice,
            model_id=self.config.model,
            metadata=metadata,
        )

    def _build_payload(self, request: SynthesisRequest) -> tuple[dict[str, Any], str]:
        model = self.config.model
        instruction = (
            request.instruction if request.instruction is not None else self.config.instruction
        )
        messages: list[dict[str, str]] = []
        audio: dict[str, Any] = {"format": "wav"}

        if model == PRESET_MODEL:
            if isinstance(request.voice, ReferenceAudio):
                raise InvalidVoiceError("mimo-v2.5-tts accepts only built-in named voices")
            if request.voice_description is not None:
                raise UnsupportedFeatureError(
                    "voice_description requires mimo-v2.5-tts-voicedesign"
                )
            voice = (
                request.voice
                if isinstance(request.voice, str)
                else self.config.voice or "mimo_default"
            )
            if voice not in PRESET_VOICES:
                raise InvalidVoiceError(f"unknown MiMo preset voice: {voice!r}")
            if instruction:
                messages.append({"role": "user", "content": instruction})
            messages.append({"role": "assistant", "content": request.text})
            audio["voice"] = voice
            resolved_voice = voice

        elif model == VOICE_CLONE_MODEL:
            if request.voice_description is not None:
                raise UnsupportedFeatureError(
                    "voice_description is not supported by the voice-clone model"
                )
            if not isinstance(request.voice, ReferenceAudio):
                raise InvalidVoiceError(
                    "mimo-v2.5-tts-voiceclone requires ReferenceAudio as request.voice"
                )
            if instruction:
                messages.append({"role": "user", "content": instruction})
            messages.append({"role": "assistant", "content": request.text})
            audio["voice"] = request.voice.data_url()
            resolved_voice = f"reference:sha256:{request.voice.fingerprint}"

        elif model == VOICE_DESIGN_MODEL:
            if request.voice is not None:
                raise InvalidVoiceError(
                    "mimo-v2.5-tts-voicedesign does not accept a named/reference voice"
                )
            if instruction is not None:
                raise InvalidRequestError(
                    "voice-design uses the user message for voice_description; "
                    "a separate instruction is ambiguous and unsupported in the MVP"
                )
            if request.voice_description is None:
                raise InvalidRequestError("mimo-v2.5-tts-voicedesign requires voice_description")
            messages.append({"role": "user", "content": request.voice_description})
            messages.append({"role": "assistant", "content": request.text})
            resolved_voice = "designed"

        else:  # defensive: SynthesisConfig already validates this
            raise InvalidRequestError(f"unsupported model: {model}")

        # Exact-text policy: the package never enables optimize_text_preview.
        return {
            "model": model,
            "messages": messages,
            "audio": audio,
            "stream": False,
        }, resolved_voice


def _extract_audio_response(response: Mapping[str, Any]) -> tuple[bytes, dict[str, Any]]:
    choices = response.get("choices")
    if not isinstance(choices, list) or not choices:
        raise BackendError("MiMo response has no choices", stage="decode")
    first = choices[0]
    if not isinstance(first, Mapping):
        raise BackendError("MiMo choices[0] must be an object", stage="decode")
    message = first.get("message")
    if not isinstance(message, Mapping):
        raise BackendError("MiMo response has no message object", stage="decode")
    audio = message.get("audio")
    if not isinstance(audio, Mapping):
        raise BackendError("MiMo response has no message.audio object", stage="decode")
    data = audio.get("data")
    if not isinstance(data, str) or not data:
        raise BackendError("MiMo response has no base64 audio data", stage="decode")
    try:
        decoded = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise BackendError("MiMo returned invalid base64 audio data", stage="decode") from exc
    return decoded, {
        "id": audio.get("id"),
        "finish_reason": first.get("finish_reason"),
    }


def _decode_wav(data: bytes) -> tuple[np.ndarray, int]:
    try:
        audio, sample_rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    except Exception as exc:
        raise BackendError("MiMo returned invalid WAV audio", stage="audio_decode") from exc
    if sample_rate != SAMPLE_RATE:
        raise BackendError(
            f"MiMo WAV sample rate must be {SAMPLE_RATE} Hz, got {sample_rate} Hz",
            stage="audio_decode",
        )
    if audio.shape[1] != 1:
        raise BackendError(
            f"MiMo WAV must be mono, got {audio.shape[1]} channels",
            stage="audio_decode",
        )
    mono = np.ascontiguousarray(audio[:, 0], dtype=np.float32)
    if mono.size == 0:
        raise BackendError("MiMo returned an empty WAV", stage="audio_decode")
    if not np.isfinite(mono).all():
        raise BackendError("MiMo WAV contains non-finite samples", stage="audio_decode")
    peak = float(np.max(np.abs(mono)))
    if peak > 1.0 + 1e-6:
        raise BackendError(
            f"MiMo WAV samples exceed normalized PCM range (peak={peak:.6f})",
            stage="audio_decode",
        )
    return mono, int(sample_rate)
