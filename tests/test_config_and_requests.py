import pytest

from mimosynth import (
    ConfigurationError,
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


@pytest.mark.parametrize("field", ["connect_timeout", "read_timeout"])
@pytest.mark.parametrize(
    "value",
    ["10", True, float("nan"), float("inf"), float("-inf"), 0, -1],
)
def test_config_rejects_invalid_timeouts(field: str, value: object) -> None:
    with pytest.raises(ConfigurationError):
        SynthesisConfig(**{field: value})


@pytest.mark.parametrize("value", ["3", True, 1.5, -1, float("nan"), float("inf")])
def test_config_rejects_invalid_max_retries(value: object) -> None:
    with pytest.raises(ConfigurationError):
        SynthesisConfig(max_retries=value)


@pytest.mark.parametrize(
    "value",
    ["0.5", True, float("nan"), float("inf"), float("-inf"), -0.1],
)
def test_config_rejects_invalid_retry_backoff(value: object) -> None:
    with pytest.raises(ConfigurationError):
        SynthesisConfig(retry_backoff=value)


@pytest.mark.parametrize("value", [None, 1, True, "", "  "])
def test_config_rejects_invalid_base_url(value: object) -> None:
    with pytest.raises(ConfigurationError):
        SynthesisConfig(base_url=value)


@pytest.mark.parametrize("value", [1, True, "", "  "])
def test_config_rejects_invalid_instruction(value: object) -> None:
    with pytest.raises(ConfigurationError):
        SynthesisConfig(instruction=value)
