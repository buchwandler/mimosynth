from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest


with MimoSynthesizer(SynthesisConfig(voice="Chloe")) as synth:
    result = synth.synthesize(
        SynthesisRequest(id="demo", text="Hello from MiMoSynth.", language="en")
    )
    print(result.sample_rate, result.audio.shape)
