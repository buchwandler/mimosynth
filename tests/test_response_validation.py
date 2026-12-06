import base64
import io

import numpy as np
import pytest
import soundfile as sf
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


def test_non_24khz_wav_response_is_rejected() -> None:
    buffer = io.BytesIO()
    sf.write(buffer, np.zeros(16, dtype=np.float32), 22_050, format="WAV")
    audio_b64 = base64.b64encode(buffer.getvalue()).decode("ascii")
    response = response_with_audio(audio_b64)
    synth = MimoSynthesizer(SynthesisConfig(), client=StubSpeechClient(response))

    with pytest.raises(BackendError, match="sample rate"):
        synth.synthesize(SynthesisRequest(id="x", text="hello", language="en"))
