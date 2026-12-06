from pathlib import Path

import httpx
import pytest
from conftest import StubSpeechClient, response_with_audio

from mimosynth import (
    PRESET_VOICES,
    BillingError,
    ConfigurationError,
    InvalidVoiceError,
    MimoClient,
    MimoSynthesizer,
    ReferenceAudio,
    SynthesisConfig,
    SynthesisRequest,
    build_synthesis_identity,
)


def test_profile_client_and_billing_redaction(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text(
        'default_profile="eu"\n[profiles.eu]\nbase_url="https://token-plan-ams.xiaomimimo.com/v1"\napi_key="tp-secret"\n'
    )
    path.chmod(0o600)

    def respond(request):
        assert str(request.url) == "https://token-plan-ams.xiaomimimo.com/v1/models"
        assert request.headers["api-key"] == "tp-secret"
        return httpx.Response(402, json={"error": {"message": "bad tp-secret"}})

    with httpx.Client(transport=httpx.MockTransport(respond)) as http:
        client = MimoClient(config_path=path, http_client=http)
        with pytest.raises(BillingError) as error:
            client.list_models()
        assert "tp-secret" not in str(error.value)
        assert error.value.status_code == 402
    with pytest.raises(ConfigurationError):
        MimoClient(
            api_key="sk-secret",
            base_url="https://token-plan-ams.xiaomimimo.com/v1",
            config_path=tmp_path / "none",
        )


def test_alias_identity_and_instruction(tmp_path: Path, reference_wav: Path, wav_b64: str) -> None:
    path = tmp_path / "config.toml"
    path.write_text(f'[voices.narrator]\ntype="clone"\npath="{reference_wav.as_posix()}"\n')
    client = StubSpeechClient(response_with_audio(wav_b64))
    client.base_url = "https://token-plan-ams.xiaomimimo.com/v1"
    config = SynthesisConfig(model="mimo-v2.5-tts-voiceclone")
    synth = MimoSynthesizer(config, client=client, config_path=path)
    request = SynthesisRequest(
        id="1", text="Hello", language="en", voice="narrator", instruction="Calm"
    )
    result = synth.synthesize(request)
    assert client.payloads[0]["messages"][0]["content"] == "Calm"
    assert (
        result.metadata["synthesis_identity"]["voice"]
        == "reference:sha256:" + ReferenceAudio(reference_wav).fingerprint
    )
    assert result.metadata["synthesis_identity"]["base_url"] == client.base_url
    assert ReferenceAudio.from_config("narrator", config_path=path).path == reference_wav
    a = build_synthesis_identity(config, request)
    b = build_synthesis_identity(config, request, base_url=client.base_url)
    assert a.cache_key != b.cache_key


def test_voice_catalog_and_invalid_audio(tmp_path: Path) -> None:
    assert set(PRESET_VOICES) == {
        "mimo_default",
        "冰糖",
        "茉莉",
        "苏打",
        "白桦",
        "Mia",
        "Chloe",
        "Milo",
        "Dean",
    }
    path = tmp_path / "bad.wav"
    path.write_bytes(b"bad")
    with pytest.raises(InvalidVoiceError):
        ReferenceAudio(path)
    path = tmp_path / "bad.mp3"
    path.touch()
    with pytest.raises(InvalidVoiceError):
        ReferenceAudio(path)


def test_mp3_reference_and_team_key(tmp_path: Path) -> None:
    path = tmp_path / "voice.mp3"
    path.write_bytes(b"ID3example")
    assert ReferenceAudio(path).data_url().startswith("data:audio/mpeg;base64,")
    client = MimoClient(
        api_key="ttp-example",
        base_url="https://token-plan-ams.xiaomimimo.com/v1",
        config_path=tmp_path / "missing",
    )
    assert client.base_url == "https://token-plan-ams.xiaomimimo.com/v1"
    client.close()
    with pytest.raises(ConfigurationError):
        MimoClient(api_key="ttp-example", config_path=tmp_path / "missing")
