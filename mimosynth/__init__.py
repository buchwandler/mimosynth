"""Public API for the request-centric Xiaomi MiMo TTS client."""

from __future__ import annotations

from .api_contract import REQUEST_API_VERSION, RequestApiContract, request_api_contract
from .client import MimoClient
from .connection_config import ConnectionSettings, default_config_path, resolve_connection_settings
from .constants import (
    API_KEY_ENV,
    BASE_URL_ENV,
    CONFIG_PATH_ENV,
    DEFAULT_BASE_URL,
    PRESET_MODEL,
    PRESET_VOICES,
    PROFILE_ENV,
    SAMPLE_RATE,
    TTS_MODELS,
    VOICE_CLONE_MODEL,
    VOICE_DESIGN_MODEL,
)
from .discovery import (
    ModelCapabilities,
    ModelDiscoveryResult,
    VoiceCapabilities,
    discover_models,
    known_models,
)
from .exceptions import (
    AuthenticationError,
    BackendError,
    BillingError,
    ConfigurationError,
    EmptyTextError,
    InvalidModelError,
    InvalidRequestError,
    InvalidVoiceError,
    MimoSynthError,
    RateLimitError,
    ServiceUnavailableError,
    SynthesisInputTooLongError,
    UnsupportedFeatureError,
)
from .reference_audio import ReferenceAudio
from .synthesis_config import SynthesisConfig
from .synthesis_identity import SynthesisIdentity, build_synthesis_identity
from .synthesis_types import RenderedSegment, RequestMeasure, SynthesisRequest, VoiceConditioning
from .synthesizer import MimoSynthesizer

try:
    from ._version import __version__, __version_tuple__
except ImportError:
    __version__ = "0.1.0"
    __version_tuple__ = (0, 1, 0)

__all__ = [
    "API_KEY_ENV",
    "BASE_URL_ENV",
    "CONFIG_PATH_ENV",
    "PROFILE_ENV",
    "ConnectionSettings",
    "default_config_path",
    "resolve_connection_settings",
    "DEFAULT_BASE_URL",
    "PRESET_MODEL",
    "PRESET_VOICES",
    "SAMPLE_RATE",
    "TTS_MODELS",
    "VOICE_CLONE_MODEL",
    "VOICE_DESIGN_MODEL",
    "REQUEST_API_VERSION",
    "RequestApiContract",
    "request_api_contract",
    "MimoClient",
    "ModelCapabilities",
    "ModelDiscoveryResult",
    "VoiceCapabilities",
    "discover_models",
    "known_models",
    "MimoSynthError",
    "ConfigurationError",
    "InvalidRequestError",
    "EmptyTextError",
    "InvalidModelError",
    "InvalidVoiceError",
    "UnsupportedFeatureError",
    "AuthenticationError",
    "BillingError",
    "RateLimitError",
    "ServiceUnavailableError",
    "BackendError",
    "SynthesisInputTooLongError",
    "ReferenceAudio",
    "SynthesisConfig",
    "SynthesisIdentity",
    "build_synthesis_identity",
    "SynthesisRequest",
    "RequestMeasure",
    "RenderedSegment",
    "VoiceConditioning",
    "MimoSynthesizer",
    "__version__",
    "__version_tuple__",
]
