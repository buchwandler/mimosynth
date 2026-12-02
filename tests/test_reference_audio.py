import base64
from pathlib import Path

import pytest

from mimosynth import InvalidVoiceError, ReferenceAudio
from mimosynth.constants import MAX_REFERENCE_BASE64_BYTES


def test_reference_audio_builds_data_url(reference_wav: Path) -> None:
    ref = ReferenceAudio(reference_wav)
    url = ref.data_url()
    assert url.startswith("data:audio/wav;base64,")
    payload = url.split(",", 1)[1]
    assert base64.b64decode(payload) == reference_wav.read_bytes()
    assert len(ref.fingerprint) == 64


def test_reference_audio_rejects_unsupported_format(tmp_path: Path) -> None:
    path = tmp_path / "voice.flac"
    path.write_bytes(b"not really flac")
    with pytest.raises(InvalidVoiceError):
        ReferenceAudio(path)


def test_reference_audio_enforces_encoded_limit(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / "voice.mp3"
    # This file only needs a valid suffix because data_url() performs the size check.
    raw_size = (MAX_REFERENCE_BASE64_BYTES * 3 // 4) + 32
    path.write_bytes(b"x" * raw_size)
    ref = ReferenceAudio(path)
    with pytest.raises(InvalidVoiceError, match="10 MB"):
        ref.data_url()
