from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest


with MimoSynthesizer(SynthesisConfig(model="mimo-v2.5-tts-voicedesign")) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="design",
            text="Hello from a designed voice.",
            language="en",
            voice_description="A calm, warm narrator with a low voice.",
        )
    )
    print(result.sample_rate, result.audio.shape)
