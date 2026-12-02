import pytest

from mimosynth import (
    EmptyTextError,
    InvalidModelError,
    InvalidRequestError,
    InvalidVoiceError,
    SynthesisConfig,
    SynthesisRequest,
)


def test_config_defaults_to_preset_model() -> None:
    config = SynthesisConfig()
    assert config.model == "mimo-v2.5-tts"
    assert config.base_url == "https://api.xiaomimimo.com/v1"


def test_config_rejects_unknown_model() -> None:
    with pytest.raises(InvalidModelError):
        SynthesisConfig(model="mimo-future")


def test_config_rejects_unknown_preset_voice() -> None:
    with pytest.raises(InvalidVoiceError):
        SynthesisConfig(voice="NotAVoice")


def test_request_requires_atomic_non_empty_text() -> None:
    with pytest.raises(EmptyTextError):
        SynthesisRequest(id="x", text="  ", language="en")


def test_request_requires_language() -> None:
    with pytest.raises(InvalidRequestError):
        SynthesisRequest(id="x", text="hello", language="")
