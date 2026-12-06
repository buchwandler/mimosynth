# VoiceRender integration

VoiceRender loads MimoSynth lazily as the optional `mimo` engine. Install the extra in the VoiceRender environment:

```bash
python -m pip install "voicerender[mimo]"
```

Keep MimoSynth credentials outside VoiceRender `RenderProfile` files. Configure them with MimoSynth profiles or environment variables. VoiceRender intentionally rejects `api_key` as an engine option. Use `connection_profile` to select a MimoSynth connection profile.

## Preset voice

```bash
voicerender profile create \
  --engine mimo \
  --target mimo-v2.5-tts \
  --voice Chloe \
  --language en-US \
  --option 'instruction="Warm narration"' \
  -o mimo-preset.renderprofile.toml
```

## Voice cloning

```bash
voicerender profile create \
  --engine mimo \
  --target mimo-v2.5-tts-voiceclone \
  --language en-US \
  --reference-wav speaker.wav \
  -o mimo-clone.renderprofile.toml
```

## Voice design

```bash
voicerender profile create \
  --engine mimo \
  --target mimo-v2.5-tts-voicedesign \
  --language en-US \
  --option 'voice_description="A calm, warm narrator"' \
  -o mimo-design.renderprofile.toml
```

## Measurement and exact text

MimoSynth reports a local character count, not authoritative provider token fit. VoiceRender should treat request-fit information as unknown. MimoSynth also preserves the exact prepared text supplied by VoiceRender and does not enable provider text optimization. Keep caller-owned text boundaries unchanged.

## Credential policy and Token Plan

Never put `api_key` in a `RenderProfile`. Use regular pay-as-you-go credentials for VoiceRender unless Xiaomi explicitly confirms that the application use is allowed by current Token Plan terms. See [Xiaomi Token Plan guidance](configuration.md#xiaomi-token-plan).
