from mimosynth import discover_models, known_models


class FakeClient:
    def list_models(self):
        return (
            "mimo-v2.5-tts",
            "mimo-v2.5-tts-voiceclone",
            "other-model",
        )


def test_static_discovery_needs_no_client() -> None:
    result = discover_models()
    assert result.source == "mimosynth.static"
    assert [item.model_id for item in result.models] == [
        "mimo-v2.5-tts",
        "mimo-v2.5-tts-voiceclone",
        "mimo-v2.5-tts-voicedesign",
    ]
    preset = result.models[0]
    assert "Chloe" in preset.voices
    assert "Mia" in preset.voices


def test_remote_discovery_filters_to_provider_models() -> None:
    result = discover_models(client=FakeClient(), verify_remote=True)
    assert result.source == "mimo./v1/models"
    assert [item.model_id for item in result.models] == [
        "mimo-v2.5-tts",
        "mimo-v2.5-tts-voiceclone",
    ]
    assert "other-model" in result.remote_model_ids


def test_known_models_are_stable() -> None:
    assert len(known_models()) == 3
