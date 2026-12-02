import base64

import pytest
from conftest import StubSpeechClient, response_with_audio

from mimosynth import BackendError, MimoSynthesizer, SynthesisConfig, SynthesisRequest


def test_invalid_base64_is_rejected() -> None:
    response = response_with_audio("AAAA")
    response["choices"][0]["message"]["audio"]["data"] = "%%%not-base64%%%"
    synth = MimoSynthesizer(SynthesisConfig(), client=StubSpeechClient(response))
    with pytest.raises(BackendError, match="base64"):
        synth.synthesize(SynthesisRequest(id="x", text="hello", language="en"))


def test_non_wav_payload_is_rejected() -> None:
    response = response_with_audio(base64.b64encode(b"not-a-wav").decode("ascii"))
    synth = MimoSynthesizer(SynthesisConfig(), client=StubSpeechClient(response))
    with pytest.raises(BackendError, match="WAV"):
        synth.synthesize(SynthesisRequest(id="x", text="hello", language="en"))


def test_missing_audio_object_is_rejected(wav_b64: str) -> None:
    response = response_with_audio(wav_b64)
    del response["choices"][0]["message"]["audio"]
    synth = MimoSynthesizer(SynthesisConfig(), client=StubSpeechClient(response))
    with pytest.raises(BackendError, match="message.audio"):
        synth.synthesize(SynthesisRequest(id="x", text="hello", language="en"))
