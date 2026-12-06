# MimoSynth

MimoSynth is a request-centric Python client for Xiaomi MiMo-V2.5 text-to-speech. It accepts caller-prepared speech text and returns one decoded mono NumPy waveform per request. It is designed for direct use and for orchestration systems such as VoiceRender.

The package supports:

- built-in voices with `mimo-v2.5-tts`;
- reference-audio voice cloning with `mimo-v2.5-tts-voiceclone`;
- text-described voice design with `mimo-v2.5-tts-voicedesign`;
- persistent connection profiles;
- exact-text synthesis;
- typed transport and provider errors;
- static model and voice discovery;
- secret-free synthesis identities.

Streaming and ASR are outside the 0.1 request API.

```{toctree}
:maxdepth: 2
:caption: User guide

quickstart
configuration
synthesis
voice-cloning
voice-design
voicerender
troubleshooting
api
changelog
```

```{warning}
Provider features, pricing, model catalogs, and Token Plan terms can change. Xiaomi's current documentation and terms are authoritative. Recheck them before choosing a credential plan or releasing an integration.
```
