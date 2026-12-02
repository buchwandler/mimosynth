from pathlib import Path

from mimosynth import (
    ReferenceAudio,
    SynthesisConfig,
    SynthesisRequest,
    build_synthesis_identity,
)


def test_identity_is_stable_and_secret_free(reference_wav: Path) -> None:
    config = SynthesisConfig(model="mimo-v2.5-tts-voiceclone")
    request = SynthesisRequest(
        id="x",
        text="hello",
        language="en",
        voice=ReferenceAudio(reference_wav),
        instruction="calm",
    )
    identity = build_synthesis_identity(config, request)
    data = identity.to_dict()
    assert data["voice"].startswith("reference:sha256:")
    assert "api_key" not in data
    assert "hello" not in str(data)
    assert len(identity.cache_key) == 64
    assert identity.cache_key == build_synthesis_identity(config, request).cache_key
