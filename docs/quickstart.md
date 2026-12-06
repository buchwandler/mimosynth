# Quickstart

MimoSynth requires Python 3.10 or later. Install the published package with:

```bash
python -m pip install mimosynth
```

For credentials and profile setup, see [Configuration](configuration.md). A minimal preset-voice request looks like this:

```python
from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest

config = SynthesisConfig(
    model="mimo-v2.5-tts",
    voice="Chloe",
)

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="hello",
            text="Hello from MimoSynth.",
            language="en",
            instruction="Warm, clear narration.",
        )
    )

print(result.sample_rate, result.audio.dtype, result.audio.shape)
```

The returned `audio` is a mono `numpy.float32` waveform. `RenderedSegment` also provides `sample_rate`, `id`, `language`, `voice`, `model_id`, diagnostics, and provider metadata. Use a context manager to close the HTTP client when the synthesizer owns it.

Save the waveform with SoundFile:

```python
import soundfile as sf

sf.write("hello.wav", result.audio, result.sample_rate)
```

`RenderedSegment` does not provide a `save()` method. Pass its waveform and sample rate to an audio library instead.

Next steps:

- [Configuration and credentials](configuration.md)
- [Synthesis models and exact-text behavior](synthesis.md)
- [Voice cloning](voice-cloning.md)
- [Voice design](voice-design.md)
- [VoiceRender integration](voicerender.md)
