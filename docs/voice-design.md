# Voice design

Voice design uses `mimo-v2.5-tts-voicedesign` and a required `voice_description`. Do not supply a preset or reference voice. In the current MVP, a separate `instruction` is rejected because the provider request has a single user-message slot and combining two instructions would be ambiguous. The requested speech remains the exact `assistant` message, and MimoSynth does not enable `optimize_text_preview`.

```python
from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest

config = SynthesisConfig(model="mimo-v2.5-tts-voicedesign")

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="design-001",
            text="A newly designed voice.",
            language="en",
            voice_description=(
                "A calm middle-aged narrator with a low, warm voice, "
                "steady pacing, and clear articulation."
            ),
        )
    )
```
