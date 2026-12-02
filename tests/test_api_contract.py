from mimosynth import REQUEST_API_VERSION, request_api_contract


def test_request_api_contract_is_small_and_versioned() -> None:
    contract = request_api_contract()
    assert REQUEST_API_VERSION == 1
    assert contract.version == 1
    assert contract.request_type == "SynthesisRequest"
    assert contract.result_type == "RenderedSegment"
    assert contract.synthesizer_type == "MimoSynthesizer"
    assert contract.caller_owns_text_boundaries is True
    assert contract.supports_named_voices is True
    assert contract.supports_reference_voice is True
    assert contract.supports_voice_design is True
    assert contract.supports_request_measurement is False
    assert contract.supports_streaming is False
