# Synthesis

MimoSynth sends one caller-prepared `SynthesisRequest` per provider request. It does not divide, rewrite, or optimize the speech text. The model is selected in `SynthesisConfig`.

## Models

| Model                       | Voice input                      | User message               | Assistant message | MimoSynth support |
| --------------------------- | -------------------------------- | -------------------------- | ----------------- | ----------------- |
| `mimo-v2.5-tts`             | Built-in voice                   | Optional style instruction | Exact speech text | Yes               |
| `mimo-v2.5-tts-voiceclone`  | WAV/MP3 reference audio data URL | Optional style instruction | Exact speech text | Yes               |
| `mimo-v2.5-tts-voicedesign` | None                             | Required voice description | Exact speech text | Yes               |

The provider documents an 8K context window for the MiMo-V2.5 TTS models. MimoSynth does not expose a provider tokenizer or guarantee that a request fits that context.

## Exact-text contract

The caller owns request boundaries. `SynthesisRequest.text` is placed unchanged in the provider's `assistant` message. MimoSynth does not enable `optimize_text_preview` and does not split long requests. Provider context rejection is surfaced as `SynthesisInputTooLongError`; split text at the caller or orchestration layer when needed.

## Request measurement

```python
measure = synth.measure_request(request)
```

This returns a local character count only. `measure.fits` and `measure.maximum` are `None`, and the unit is `characters`. It is informational and does not predict whether the provider will accept the request.

## Model discovery

Static discovery is local and does not need credentials or a network connection:

```python
from mimosynth import discover_models

for model in discover_models().models:
    print(model.model_id, model.voices)
```

Remote verification is optional and calls the provider's model-list endpoint:

```python
from mimosynth import MimoClient, discover_models

with MimoClient() as client:
    result = discover_models(client=client, verify_remote=True)
```

## Built-in voices

This is the built-in voice catalog known to this package version. Provider catalogs can change. `mimo_default` is cluster-dependent.

| Voice          | Catalog language  | Catalog gender    |
| -------------- | ----------------- | ----------------- |
| `mimo_default` | Provider-selected | Provider-selected |
| `冰糖`         | Chinese           | Female            |
| `茉莉`         | Chinese           | Female            |
| `苏打`         | Chinese           | Male              |
| `白桦`         | Chinese           | Male              |
| `Mia`          | English           | Female            |
| `Chloe`        | English           | Female            |
| `Milo`         | English           | Male              |
| `Dean`         | English           | Male              |

Use the model and voices reported by `discover_models()` for the capabilities known to the installed package version.
