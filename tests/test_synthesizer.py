from pathlib import Path

import numpy as np
import pytest

from conftest import StubSpeechClient, response_with_audio
from mimosynth import (
    InvalidRequestError,
    InvalidVoiceError,
    MimoSynthesizer,
    ReferenceAudio,
    SynthesisConfig,
    SynthesisRequest,
    UnsupportedFeatureError,
)


def test_preset_payload_preserves_exact_text(wav_b64: str) -> None:
    client = StubSpeechClient(response_with_audio(wav_b64))
    synth = MimoSynthesizer(SynthesisConfig(voice="Chloe"), client=client)
    text = "Exact text — including punctuation (and parentheses)."
    result = synth.synthesize(
        SynthesisRequest(
            id="p1",
            text=text,
            language="en",
            instruction="Warm narration.",
        )
    )
    payload = client.payloads[0]
    assert payload == {
        "model": "mimo-v2.5-tts",
        "messages": [
            {"role": "user", "content": "Warm narration."},
            {"role": "assistant", "content": text},
        ],
        "audio": {"format": "wav", "voice": "Chloe"},
        "stream": False,
    }
    assert "optimize_text_preview" not in payload["audio"]
    assert result.sample_rate == 24_000
    assert result.audio.dtype == np.float32
    assert result.audio.ndim == 1
    assert result.metadata["completion_id"] == "completion-1"


def test_clone_payload_uses_reference_data_url(reference_wav: Path, wav_b64: str) -> None:
    client = StubSpeechClient(response_with_audio(wav_b64, model="mimo-v2.5-tts-voiceclone"))
    synth = MimoSynthesizer(SynthesisConfig(model="mimo-v2.5-tts-voiceclone"), client=client)
    ref = ReferenceAudio(reference_wav)
    result = synth.synthesize(
        SynthesisRequest(id="c1", text="Clone me.", language="en", voice=ref)
    )
    payload = client.payloads[0]
    assert payload["model"] == "mimo-v2.5-tts-voiceclone"
    assert payload["messages"] == [{"role": "assistant", "content": "Clone me."}]
    assert payload["audio"]["format"] == "wav"
    assert payload["audio"]["voice"].startswith("data:audio/wav;base64,")
    assert result.voice.startswith("reference:sha256:")


def test_clone_requires_reference_audio(wav_b64: str) -> None:
    client = StubSpeechClient(response_with_audio(wav_b64))
    synth = MimoSynthesizer(SynthesisConfig(model="mimo-v2.5-tts-voiceclone"), client=client)
    with pytest.raises(InvalidVoiceError):
        synth.synthesize(SynthesisRequest(id="c1", text="Clone me.", language="en"))


def test_design_payload_uses_required_user_description(wav_b64: str) -> None:
    client = StubSpeechClient(response_with_audio(wav_b64, model="mimo-v2.5-tts-voicedesign"))
    synth = MimoSynthesizer(SynthesisConfig(model="mimo-v2.5-tts-voicedesign"), client=client)
    synth.synthesize(
        SynthesisRequest(
            id="d1",
            text="Designed text.",
            language="en",
            voice_description="Young male narrator, warm and confident.",
        )
    )
    assert client.payloads[0] == {
        "model": "mimo-v2.5-tts-voicedesign",
        "messages": [
            {"role": "user", "content": "Young male narrator, warm and confident."},
            {"role": "assistant", "content": "Designed text."},
        ],
        "audio": {"format": "wav"},
        "stream": False,
    }


def test_design_rejects_separate_instruction_in_mvp(wav_b64: str) -> None:
    client = StubSpeechClient(response_with_audio(wav_b64))
    synth = MimoSynthesizer(SynthesisConfig(model="mimo-v2.5-tts-voicedesign"), client=client)
    with pytest.raises(InvalidRequestError, match="ambiguous"):
        synth.synthesize(
            SynthesisRequest(
                id="d1",
                text="Designed text.",
                language="en",
                instruction="Speak slowly",
                voice_description="Low narrator voice",
            )
        )


def test_preset_rejects_voice_description(wav_b64: str) -> None:
    client = StubSpeechClient(response_with_audio(wav_b64))
    synth = MimoSynthesizer(SynthesisConfig(), client=client)
    with pytest.raises(UnsupportedFeatureError):
        synth.synthesize(
            SynthesisRequest(
                id="x",
                text="hello",
                language="en",
                voice_description="voice",
            )
        )


def test_measurement_does_not_claim_provider_token_fit(wav_b64: str) -> None:
    client = StubSpeechClient(response_with_audio(wav_b64))
    synth = MimoSynthesizer(SynthesisConfig(), client=client)
    measured = synth.measure_request(SynthesisRequest(id="x", text="hello", language="en"))
    assert measured.fits is None
    assert measured.amount == 5
    assert measured.maximum is None
    assert measured.unit == "characters"
