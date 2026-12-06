# Configuration

MimoSynth resolves credentials and connection settings from constructor arguments, environment variables, and a local TOML file. Credentials are not stored in `SynthesisConfig`.

## Credential methods

The supported environment variables are:

| Variable           | Purpose                                  |
| ------------------ | ---------------------------------------- |
| `MIMO_API_KEY`     | API key for the selected connection      |
| `MIMO_BASE_URL`    | API base URL                             |
| `MIMO_PROFILE`     | Name of the connection profile to select |
| `MIMOSYNTH_CONFIG` | Override the configuration file path     |

You can also pass `api_key`, `base_url`, `profile`, and `config_path` to `MimoSynthesizer` or `MimoClient`. Static model discovery does not require credentials or network access.

## Configuration file location

`default_config_path()` uses the following order:

1. `MIMOSYNTH_CONFIG`, when set;
2. on Windows, `%APPDATA%/mimosynth/config.toml` when `APPDATA` is set;
3. `$XDG_CONFIG_HOME/mimosynth/config.toml`, when set;
4. `~/.config/mimosynth/config.toml`.

An explicit `config_path` constructor argument selects a file directly. The configuration format version is `1`.

## Profiles and local voice aliases

```toml
version = 1
default_profile = "payg"

[profiles.payg]
base_url = "https://api.xiaomimimo.com/v1"
api_key = "sk-REPLACE_WITH_YOUR_KEY"

[voices.narrator]
type = "clone"
path = "voices/narrator.wav"
```

A relative voice path is resolved relative to the configuration file. A voice alias is local configuration, not a provider-side voice resource. Use it with `voice="narrator"` in a clone request or `ReferenceAudio.from_config("narrator")`.

## Precedence

For the API key, the order is:

```text
explicit constructor api_key
> MIMO_API_KEY
> selected profile api_key
```

For the base URL, the order is:

```text
explicit synthesizer/client base_url
> non-default legacy SynthesisConfig.base_url
> MIMO_BASE_URL
> selected profile base_url
> DEFAULT_BASE_URL
```

For profile selection, the order is:

```text
explicit profile
> MIMO_PROFILE
> default_profile from the configuration file
```

The default pay-as-you-go URL is `https://api.xiaomimimo.com/v1`.

## Credential security

The configuration file contains plaintext credentials. Do not commit it or include it in support bundles. On POSIX systems, restrict the file to the owning user with mode `0600`, and keep its parent configuration directory private, for example mode `0700`. MimoSynth warns when a configuration containing profile credentials is accessible by group or others.

MimoSynth's typed errors and synthesis identities are designed not to expose API keys. Synthesis identities hash text, instructions, and voice descriptions instead of storing their plaintext. Reference-voice identity uses the audio content fingerprint, not its local path. VoiceRender profiles must not contain API keys. Keep credentials in MimoSynth profiles or environment variables.

## Xiaomi Token Plan

MimoSynth can connect to Xiaomi Token Plan endpoints when given the corresponding `tp-` individual or `ttp-` team credential. Token Plan endpoints are region-specific. For example, the European endpoint is `https://token-plan-ams.xiaomimimo.com/v1`.

Technical connectivity does not establish that an application use is permitted by the plan terms. Xiaomi currently restricts Token Plan quota to programming-tool scenarios and prohibits clearly non-coding automated scripts and custom application backends. Use regular pay-as-you-go (`sk-`) credentials for application integrations such as VoiceRender unless Xiaomi explicitly confirms that the use case is allowed. Check Xiaomi's current [Token Plan access documentation](https://mimo.mi.com/docs/en-US/tokenplan/Token%20Plan/quick-access) and [subscription terms](https://mimo.mi.com/docs/en-US/tokenplan/Token%20Plan/subscription).
