"""Opt-in release smoke against the regular MiMo API."""

import os

import numpy as np
import pytest

from mimosynth import MimoSynthesizer, SynthesisConfig, SynthesisRequest


@pytest.mark.slow
@pytest.mark.skipif(
    os.environ.get("MIMOSYNTH_LIVE_SMOKE") != "1", reason="live provider smoke is opt-in"
)
def test_live_payg_preset():
    with MimoSynthesizer(
        SynthesisConfig(model="mimo-v2.5-tts", voice="Chloe"),
        base_url="https://api.xiaomimimo.com/v1",
    ) as synth:
        result = synth.synthesize(
            SynthesisRequest(id="release-smoke", text="Hello from MimoSynth.", language="en")
        )
    assert result.sample_rate == 24000
    assert result.audio.dtype == np.float32
    assert result.audio.ndim == 1 and result.audio.size > 0
    assert np.isfinite(result.audio).all()
