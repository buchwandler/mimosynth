# MimoSynth

MimoSynth is a request-centric Python client for Xiaomi MiMo-V2.5 text-to-speech. It accepts caller-prepared speech text and returns a decoded mono `numpy.float32` waveform. It is designed for direct use and for orchestration systems such as VoiceRender.

Supported models:

- `mimo-v2.5-tts` with built-in voices
- `mimo-v2.5-tts-voiceclone` with WAV/MP3 reference audio
- `mimo-v2.5-tts-voicedesign` with a text voice description

MimoSynth preserves the exact requested text and provides typed errors, static model discovery, and secret-free synthesis identities. Streaming and ASR are outside the 0.1 request API.

## Installation

Install the published package:

```bash
python -m pip install mimosynth
```

## Configure credentials

Create `~/.config/mimosynth/config.toml` (or use `$XDG_CONFIG_HOME/mimosynth/config.toml`; on Windows use `%APPDATA%/mimosynth/config.toml`):

```toml
version = 1
default_profile = "payg"

[profiles.payg]
base_url = "https://api.xiaomimimo.com/v1"
api_key = "sk-REPLACE_WITH_YOUR_KEY"
```

Alternatively, set `MIMO_API_KEY`. Configuration files contain plaintext credentials. Do not commit them. On POSIX, restrict the directory and file permissions, for example with `chmod 700 ~/.config/mimosynth` and `chmod 600 ~/.config/mimosynth/config.toml`.

## Preset voice

```python
from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest

config = SynthesisConfig(model="mimo-v2.5-tts", voice="Chloe")

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="hello",
            text="Hello from MimoSynth.",
            language="en",
            instruction="Warm, clear narration.",
        )
    )

print(result.sample_rate, result.audio.shape)
```

## Documentation

The full documentation is available at [mimosynth.readthedocs.io](https://mimosynth.readthedocs.io/).

- [Configuration and credentials](docs/configuration.md)
- [Synthesis models and exact-text behavior](docs/synthesis.md)
- [Voice cloning](docs/voice-cloning.md)
- [Voice design](docs/voice-design.md)
- [VoiceRender integration](docs/voicerender.md)
- [API reference](docs/api.md)
- [Troubleshooting](docs/troubleshooting.md)

## Development

```bash
git clone https://github.com/buchwandler/mimosynth
cd mimosynth
python -m pip install -e ".[dev]"
python -m pip install -r docs/requirements.txt
pytest -m "not slow"
ruff check mimosynth tests
ruff format --check mimosynth tests
mypy mimosynth
python docs/make.py html
python docs/make.py linkcheck
```

## Xiaomi documentation

Provider features, prices, catalogs, and terms can change. Xiaomi's current documentation is authoritative.

- [MiMo models](https://mimo.mi.com/docs/en-US/quick-start/model)
- [MiMo speech synthesis](https://mimo.mi.com/docs/en-US/quick-start/usage-guide/audio/speech-synthesis-v2.5)
- [TTS API](https://mimo.mi.com/docs/en-US/api/audio/tts-post)
- [Token Plan access](https://mimo.mi.com/docs/en-US/tokenplan/Token%20Plan/quick-access)
- [Token Plan subscription terms](https://mimo.mi.com/docs/en-US/tokenplan/Token%20Plan/subscription)

Use regular pay-as-you-go credentials for application integrations such as VoiceRender unless Xiaomi explicitly confirms that the use case is permitted under current Token Plan terms.
