"""MiMo TTS constants and provider metadata."""

from __future__ import annotations

DEFAULT_BASE_URL = "https://api.xiaomimimo.com/v1"
API_KEY_ENV = "MIMO_API_KEY"
SAMPLE_RATE = 24_000

PRESET_MODEL = "mimo-v2.5-tts"
VOICE_CLONE_MODEL = "mimo-v2.5-tts-voiceclone"
VOICE_DESIGN_MODEL = "mimo-v2.5-tts-voicedesign"
TTS_MODELS = (PRESET_MODEL, VOICE_CLONE_MODEL, VOICE_DESIGN_MODEL)

PRESET_VOICES = (
    "mimo_default",
    "冰糖",
    "茉莉",
    "苏打",
    "白桦",
    "Mia",
    "Chloe",
    "Milo",
    "Dean",
)

# Provider documentation says the converted Base64 string must not exceed 10 MB.
MAX_REFERENCE_BASE64_BYTES = 10 * 1024 * 1024
