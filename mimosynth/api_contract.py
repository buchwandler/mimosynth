"""Stable capability declaration for VoiceRender-style integrations."""

from __future__ import annotations

from dataclasses import dataclass

REQUEST_API_VERSION = 1


@dataclass(frozen=True, slots=True)
class RequestApiContract:
    version: int
    request_type: str
    result_type: str
    synthesizer_type: str
    synthesize_method: str
    measurement_method: str
    discovery_method: str
    caller_owns_text_boundaries: bool
    supports_named_voices: bool
    supports_reference_voice: bool
    supports_voice_design: bool
    supports_request_measurement: bool
    supports_streaming: bool


def request_api_contract() -> RequestApiContract:
    return RequestApiContract(
        version=REQUEST_API_VERSION,
        request_type="SynthesisRequest",
        result_type="RenderedSegment",
        synthesizer_type="MimoSynthesizer",
        synthesize_method="synthesize",
        measurement_method="measure_request",
        discovery_method="discover_models",
        caller_owns_text_boundaries=True,
        supports_named_voices=True,
        supports_reference_voice=True,
        supports_voice_design=True,
        supports_request_measurement=False,
        supports_streaming=False,
    )
