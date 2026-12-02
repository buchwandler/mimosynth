# MimoSynth

MimoSynth is a small request-centric Python package for the Xiaomi MiMo-V2.5-TTS API.
It is intended to be usable directly and as a clean engine boundary for systems such as
VoiceRender.

The MVP supports:

- `mimo-v2.5-tts` with MiMo built-in voices
- `mimo-v2.5-tts-voiceclone` with local WAV/MP3 references
- `mimo-v2.5-tts-voicedesign` with a text voice description
- non-streaming WAV output decoded to mono `numpy.float32`
- static model/voice capability discovery and optional `/v1/models` verification
- bounded retries for timeouts, HTTP 408/429, and transient 5xx failures
- secret-free synthesis identities suitable for cache keys
- a small versioned request API contract for downstream adapters

Streaming and ASR are intentionally out of scope for this first MVP.

## Packaging

This repository deliberately uses a flat package layout:

```text
mimosynth/
pyproject.toml
setup.py
```

There is no `src/` directory. Versioning is dynamic through `setuptools_scm`; Git tags are
the source of truth in a normal checkout. Source archives without VCS metadata fall back
to `0.1.0`.

## Install

```bash
pip install -e .
export MIMO_API_KEY="..."
```

## Preset voice

```python
from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest

config = SynthesisConfig(model="mimo-v2.5-tts", voice="Chloe")

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="hello",
            text="Hello from MiMo.",
            language="en",
            instruction="Warm, clear narration at a measured pace.",
        )
    )

print(result.sample_rate, result.audio.shape)
```

## Voice clone

```python
from mimosynth import MimoSynthesizer, ReferenceAudio, SynthesisConfig, SynthesisRequest

config = SynthesisConfig(model="mimo-v2.5-tts-voiceclone")
reference = ReferenceAudio("voice.wav")

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="clone",
            text="This uses the reference timbre.",
            language="en",
            voice=reference,
        )
    )
```

## Voice design

```python
from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest

config = SynthesisConfig(model="mimo-v2.5-tts-voicedesign")

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="design",
            text="A new voice generated from a description.",
            language="en",
            voice_description="A calm middle-aged narrator with a low, warm voice.",
        )
    )
```

## Exact-text policy

MimoSynth never enables MiMo's `optimize_text_preview`. The `assistant` message always
contains exactly `SynthesisRequest.text`. This is important for deterministic document
rendering systems where the caller owns speech boundaries and source-text identity.

## Discovery

Static discovery does not require credentials or network access:

```python
from mimosynth import discover_models

result = discover_models()
for model in result.models:
    print(model.model_id, model.voices)
```

Remote verification can be requested explicitly:

```python
from mimosynth import MimoClient, discover_models

with MimoClient() as client:
    result = discover_models(client=client, verify_remote=True)
```

## Provider documentation used by this MVP

- https://mimo.mi.com/docs/en-US/quick-start/model
- https://mimo.mi.com/docs/en-US/quick-start/usage-guide/audio/speech-synthesis
- https://mimo.mi.com/docs/en-US/api/audio/tts-post
- https://mimo.mi.com/docs/en-US/api/model/list-models
- https://mimo.mi.com/docs/en-US/api/guidance/rate-limit
