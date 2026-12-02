"""Clone a permitted voice using a configured Token Plan profile."""

from mimosynth import MimoSynthesizer, ReferenceAudio, SynthesisConfig, SynthesisRequest

config = SynthesisConfig(model="mimo-v2.5-tts-voiceclone")
reference = ReferenceAudio("voice.wav")

with MimoSynthesizer(config) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="clone-demo",
            text="This sentence uses my cloned reference voice.",
            language="en",
            voice=reference,
            instruction="Calm, natural delivery.",
        )
    )

print(result.sample_rate, result.audio.shape)
