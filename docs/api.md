# API reference

This reference documents the public MimoSynth API. Private helpers are intentionally excluded.

## Synthesis

```{autoclass} mimosynth.MimoSynthesizer
:members:
```

```{autoclass} mimosynth.SynthesisConfig
:members:
```

```{autoclass} mimosynth.SynthesisRequest
:members:
```

```{autoclass} mimosynth.RenderedSegment
:members:
```

```{autoclass} mimosynth.RequestMeasure
:members:
```

## Reference audio

```{autoclass} mimosynth.ReferenceAudio
:members:
```

## Discovery

```{autofunction} mimosynth.discover_models

```

```{autofunction} mimosynth.known_models

```

Discovery result types are `ModelDiscoveryResult`, `ModelCapabilities`, and `VoiceCapabilities`.

## Connection configuration

```{autofunction} mimosynth.default_config_path

```

```{autofunction} mimosynth.resolve_connection_settings

```

## Stable integration contract

```{autofunction} mimosynth.request_api_contract

```

`REQUEST_API_VERSION` currently equals `1`. The contract states that callers own text boundaries, named voices, reference voices, and voice design are supported, request measurement is non-authoritative, and streaming is not supported.

## Public exception hierarchy

All public errors derive from `MimoSynthError`.

- `ConfigurationError`
- `InvalidRequestError`, including `EmptyTextError`, `InvalidModelError`, `InvalidVoiceError`, `UnsupportedFeatureError`, and `SynthesisInputTooLongError`
- `AuthenticationError`
- `BillingError`
- `RateLimitError`
- `ServiceUnavailableError`
- `BackendError`

Exception messages and diagnostic metadata are designed to avoid exposing credentials. See [Troubleshooting](troubleshooting.md) for common failures.
