from pathlib import Path

from mimosynth import MimoSynthesizer, ReferenceAudio, SynthesisConfig, SynthesisRequest


reference = ReferenceAudio(Path("voice.wav"))
with MimoSynthesizer(SynthesisConfig(model="mimo-v2.5-tts-voiceclone")) as synth:
    result = synth.synthesize(
        SynthesisRequest(
            id="clone",
            text="Hello from a cloned voice.",
            language="en",
            voice=reference,
        )
    )
    print(result.sample_rate, result.audio.shape)
