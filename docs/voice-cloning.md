# Voice cloning

Voice cloning uses `mimo-v2.5-tts-voiceclone` and a local WAV or MP3 reference. MimoSynth validates that the file exists, has a supported extension, and is non-empty. WAV files are checked with the audio reader. The reference audio is Base64-encoded and sent with each synthesis request. The encoded string must not exceed the documented 10 MB limit.

There is no provider-side training or enrollment object in the MimoSynth MVP. The reference is supplied again for each request. Use only audio that you have permission to use for voice reproduction.

```python
from mimosynth import (
    MimoSynthesizer,
    ReferenceAudio,
    SynthesisConfig,
    SynthesisRequest,
)

config = SynthesisConfig(model="mimo-v2.5-tts-voiceclone")
reference = ReferenceAudio("speaker.wav")

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="clone-001",
            text="This uses the reference timbre.",
            language="en",
            voice=reference,
            instruction="Calm and measured.",
        )
    )
```

A local alias can point to the file in the MimoSynth configuration:

```toml
[voices.narrator]
type = "clone"
path = "voices/narrator.wav"
```

Then use `voice="narrator"` in a clone request or resolve it explicitly with `ReferenceAudio.from_config("narrator")`. The alias is local configuration, not a provider voice ID. Relative paths are resolved from the configuration file.

The synthesis identity uses a SHA-256 fingerprint of the reference content. It does not include the local filesystem path or raw audio bytes.
